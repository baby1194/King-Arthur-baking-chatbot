"""
Web scraper for King Arthur Baking website
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse, parse_qs

import requests
from bs4 import BeautifulSoup
from loguru import logger
from playwright.sync_api import sync_playwright, Browser, Page, TimeoutError as PlaywrightTimeoutError
from tqdm import tqdm

from config.settings import settings
from .validators import ProductValidator


class KingArthurScraper:
    """Scraper for King Arthur Baking products"""
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        delay: Optional[float] = None,
        timeout: Optional[int] = None,
        use_playwright: bool = True,
    ):
        """
        Initialize the scraper
        
        Args:
            base_url: Base URL for scraping (defaults to settings)
            delay: Delay between requests in seconds (defaults to settings)
            timeout: Request timeout in seconds (defaults to settings)
            use_playwright: Use Playwright for JavaScript rendering (default: True)
        """
        self.base_url = base_url or settings.SCRAPING_BASE_URL
        self.delay = delay or settings.SCRAPING_DELAY
        self.timeout = timeout or settings.SCRAPING_TIMEOUT
        self.use_playwright = use_playwright
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        
    def __enter__(self):
        """Context manager entry"""
        if self.use_playwright:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(headless=True)
            self.page = self.browser.new_page()
            self.page.set_default_timeout(self.timeout * 1000)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        if self.browser:
            self.browser.close()
        if self.use_playwright and hasattr(self, 'playwright'):
            self.playwright.stop()
        self.session.close()
    
    def _make_request(self, url: str, retries: int = 3) -> Optional[requests.Response]:
        """
        Make HTTP request with retry logic
        
        Args:
            url: URL to request
            retries: Number of retries
            
        Returns:
            Response object or None if failed
        """
        for attempt in range(retries):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                return response
            except requests.RequestException as e:
                logger.warning(f"Request failed (attempt {attempt + 1}/{retries}): {e}")
                if attempt < retries - 1:
                    time.sleep(self.delay * (attempt + 1))
                else:
                    logger.error(f"Failed to fetch {url} after {retries} attempts")
                    return None
    
    def _get_page_content(self, url: str) -> Optional[str]:
        """
        Get page content using Playwright or requests
        
        Args:
            url: URL to fetch
            
        Returns:
            HTML content or None if failed
        """
        if self.use_playwright and self.page:
            try:
                self.page.goto(url, wait_until='networkidle')
                time.sleep(self.delay)  # Wait for any dynamic content
                return self.page.content()
            except PlaywrightTimeoutError as e:
                logger.error(f"Playwright timeout for {url}: {e}")
                return None
            except Exception as e:
                logger.error(f"Playwright error for {url}: {e}")
                return None
        else:
            response = self._make_request(url)
            return response.text if response else None
    
    def _extract_category_id(self, url: str) -> Optional[str]:
        """
        Derive the Demandware category id (cgid) from a URL.
        
        Args:
            url: URL to inspect
            
        Returns:
            Category id string or None
        """
        parsed = urlparse(url)
        query_params = parse_qs(parsed.query)
        if 'cgid' in query_params:
            return query_params['cgid'][0]
        
        path_parts = [part for part in parsed.path.split('/') if part]
        if path_parts:
            return path_parts[-1]
        return None
    
    def _fetch_ajax_product_fragments(self, page_size: int = 48) -> List[str]:
        """
        Fetch all product listing fragments via the Demandware AJAX endpoint.
        
        Args:
            page_size: Number of products per AJAX batch
            
        Returns:
            List of HTML fragments containing product tiles
        """
        cgid = self._extract_category_id(self.base_url)
        if not cgid:
            logger.warning("Unable to determine category id (cgid); falling back to static HTML")
            return []
        
        endpoint = urljoin(self.base_url, '/on/demandware.store/Sites-KAB-Site/en_US/Search-ShowAjax')
        fragments = []
        start = 0
        headers = self.session.headers.copy()
        headers.setdefault('X-Requested-With', 'XMLHttpRequest')
        
        while True:
            params = {'cgid': cgid, 'start': start, 'sz': page_size}
            try:
                response = self.session.get(endpoint, params=params, headers=headers, timeout=self.timeout)
                response.raise_for_status()
            except requests.RequestException as exc:
                logger.warning(f"AJAX request failed for start={start}: {exc}")
                break
            
            fragment = ''
            has_more = False
            try:
                data = response.json()
                product_grid = data.get('productGrid') or data.get('grid') or {}
                if isinstance(product_grid, dict):
                    fragment = (
                        product_grid.get('items') or
                        product_grid.get('itemsHtml') or
                        product_grid.get('html') or
                        product_grid.get('content') or
                        ''
                    )
                    has_more = bool(product_grid.get('hasMore') or product_grid.get('showMore'))
                else:
                    fragment = data.get('content') if isinstance(data, dict) else ''
            except ValueError:
                fragment = response.text
                has_more = '"hasMore":true' in fragment or '"showMore":true' in fragment
            
            fragment = (fragment or '').strip()
            if not fragment:
                logger.info("No further AJAX fragments returned; stopping pagination")
                break
            
            fragments.append(fragment)
            logger.info(f"Fetched AJAX fragment starting at {start} (total fragments: {len(fragments)})")
            
            if not has_more:
                break
            
            start += page_size
            time.sleep(self.delay)
        
        return fragments
    
    def _parse_product_listing(self, html: str) -> List[Dict[str, str]]:
        """
        Parse product listing page to extract product URLs
        
        Args:
            html: HTML content of the listing page
            
        Returns:
            List of product URLs and basic info
        """
        soup = BeautifulSoup(html, 'lxml')
        products = []
        
        # Try multiple selectors for product links
        # Common patterns for e-commerce sites
        selectors = [
            'a[href*="/products/"]',
            'a[href*="/product/"]',
            '.product-item a',
            '.product-card a',
            '.product-link',
            '[data-product-id] a',
        ]
        
        product_links = set()
        for selector in selectors:
            links = soup.select(selector)
            for link in links:
                href = link.get('href', '')
                if href and ('product' in href.lower() or '/p/' in href):
                    full_url = urljoin(self.base_url, href)
                    if full_url not in product_links:
                        product_links.add(full_url)
                        products.append({
                            'url': full_url,
                            'title': link.get_text(strip=True) or link.get('title', ''),
                        })
        
        # If no products found with specific selectors, try to find all links
        if not products:
            logger.warning("No products found with standard selectors, trying generic approach")
            all_links = soup.find_all('a', href=True)
            for link in all_links:
                href = link.get('href', '')
                text = link.get_text(strip=True)
                # Look for product-like URLs
                if any(keyword in href.lower() for keyword in ['product', '/p/', '/item/']):
                    full_url = urljoin(self.base_url, href)
                    if full_url not in product_links:
                        product_links.add(full_url)
                        products.append({
                            'url': full_url,
                            'title': text,
                        })
        
        logger.info(f"Found {len(products)} products on listing page")
        return products
    
    def _extract_product_details(self, html: str, url: str) -> Dict[str, any]:
        """
        Extract product details from product page
        
        Args:
            html: HTML content of the product page
            url: Product URL
            
        Returns:
            Dictionary with product details
        """
        soup = BeautifulSoup(html, 'lxml')
        
        product = {
            'url': url,
            'scraped_at': datetime.now().isoformat(),
            'name': '',
            'description': '',
            'price': '',
            'sku': '',
            'images': [],
            'category': 'Mixes',
            'availability': '',
            'ingredients': '',
            'nutrition_info': '',
        }
        
        # Extract product name
        name_selectors = [
            'h1.product-title',
            'h1[class*="product"]',
            '.product-name',
            'h1',
            '.product-info h1',
        ]
        for selector in name_selectors:
            name_elem = soup.select_one(selector)
            if name_elem:
                product['name'] = name_elem.get_text(strip=True)
                break
        
        # Extract description
        desc_selectors = [
            '.product-description',
            '.product-details',
            '[class*="description"]',
            '.product-info p',
            '#product-description',
        ]
        for selector in desc_selectors:
            desc_elem = soup.select_one(selector)
            if desc_elem:
                product['description'] = desc_elem.get_text(strip=True)
                break
        
        # If no description found, try to get all paragraphs
        if not product['description']:
            paragraphs = soup.find_all('p')
            desc_texts = [p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 50]
            if desc_texts:
                product['description'] = ' '.join(desc_texts[:3])  # First 3 paragraphs
        
        # Extract price
        price_selectors = [
            '.price',
            '.product-price',
            '[class*="price"]',
            '.price-current',
            '[data-price]',
        ]
        for selector in price_selectors:
            price_elem = soup.select_one(selector)
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                # Extract numeric price
                import re
                price_match = re.search(r'[\d,]+\.?\d*', price_text.replace(',', ''))
                if price_match:
                    product['price'] = price_match.group()
                else:
                    product['price'] = price_text
                break
        
        # Extract SKU
        sku_selectors = [
            '.sku',
            '[data-sku]',
            '[class*="sku"]',
            '.product-sku',
        ]
        for selector in sku_selectors:
            sku_elem = soup.select_one(selector)
            if sku_elem:
                product['sku'] = sku_elem.get_text(strip=True) or sku_elem.get('data-sku', '')
                break
        
        # Extract from URL or meta tags if SKU not found
        if not product['sku']:
            # Try to extract from URL
            url_parts = url.split('/')
            for part in reversed(url_parts):
                if part and part not in ['product', 'products', 'item', 'p']:
                    product['sku'] = part
                    break
        
        # Extract images
        img_selectors = [
            '.product-images img',
            '.product-gallery img',
            '[class*="product-image"] img',
            '.main-product-image',
            'img[src*="product"]',
        ]
        images = set()
        for selector in img_selectors:
            img_elems = soup.select(selector)
            for img in img_elems:
                img_src = img.get('src') or img.get('data-src') or img.get('data-lazy-src')
                if img_src:
                    full_img_url = urljoin(url, img_src)
                    if full_img_url not in images and 'product' in img_src.lower():
                        images.add(full_img_url)
        
        # If no product images found, get all images
        if not images:
            all_imgs = soup.find_all('img', src=True)
            for img in all_imgs:
                img_src = img.get('src') or img.get('data-src')
                if img_src and any(keyword in img_src.lower() for keyword in ['product', 'item']):
                    full_img_url = urljoin(url, img_src)
                    images.add(full_img_url)
        
        product['images'] = list(images)[:10]  # Limit to 10 images
        
        # Extract availability
        availability_selectors = [
            '.availability',
            '.in-stock',
            '.out-of-stock',
            '[class*="availability"]',
            '[class*="stock"]',
        ]
        for selector in availability_selectors:
            avail_elem = soup.select_one(selector)
            if avail_elem:
                product['availability'] = avail_elem.get_text(strip=True)
                break
        
        # Extract from meta tags
        meta_tags = soup.find_all('meta')
        for meta in meta_tags:
            property_attr = meta.get('property') or meta.get('name', '').lower()
            content = meta.get('content', '')
            
            if 'product:price' in property_attr and not product['price']:
                product['price'] = content
            elif 'product:availability' in property_attr and not product['availability']:
                product['availability'] = content
            elif 'description' in property_attr and not product['description']:
                product['description'] = content
        
        # Extract ingredients and nutrition if available
        # Look for common section headers
        for header in soup.find_all(['h2', 'h3', 'h4']):
            header_text = header.get_text(strip=True).lower()
            if 'ingredient' in header_text:
                next_p = header.find_next('p')
                if next_p:
                    product['ingredients'] = next_p.get_text(strip=True)
            elif 'nutrition' in header_text:
                next_p = header.find_next('p')
                if next_p:
                    product['nutrition_info'] = next_p.get_text(strip=True)
        
        return product
    
    def _find_pagination(self, html: str) -> List[str]:
        """
        Find pagination links
        
        Args:
            html: HTML content of the listing page
            
        Returns:
            List of pagination URLs
        """
        soup = BeautifulSoup(html, 'lxml')
        pagination_urls = [self.base_url]  # Include first page
        
        # Look for pagination links
        pagination_selectors = [
            '.pagination a',
            '.pager a',
            '[class*="pagination"] a',
            '[class*="pager"] a',
            'a[href*="page="]',
            'a[href*="p="]',
        ]
        
        for selector in pagination_selectors:
            links = soup.select(selector)
            for link in links:
                href = link.get('href', '')
                if href:
                    full_url = urljoin(self.base_url, href)
                    if full_url not in pagination_urls and full_url != self.base_url:
                        pagination_urls.append(full_url)
        
        # Also try to construct pagination URLs
        # Common patterns: ?page=2, /page/2, ?p=2
        if len(pagination_urls) == 1:
            # Try to find "next" button or page numbers
            next_button = soup.find('a', string=lambda text: text and 'next' in text.lower())
            if next_button:
                next_href = next_button.get('href', '')
                if next_href:
                    pagination_urls.append(urljoin(self.base_url, next_href))
        
        return pagination_urls
    
    def scrape_all_products(self, max_pages: Optional[int] = None) -> List[Dict[str, any]]:
        """
        Scrape all products from the Mixes category
        
        Args:
            max_pages: Maximum number of pages to scrape (None for all)
            
        Returns:
            List of product dictionaries
        """
        logger.info(f"Starting to scrape products from {self.base_url}")
        all_products = []
        product_urls = set()
        
        # Get first page to find pagination
        logger.info("Fetching first page...")
        first_page_html = self._get_page_content(self.base_url)
        if not first_page_html:
            logger.error("Failed to fetch first page")
            return []
        
        listing_pages: List[str] = []
        
        if self.use_playwright:
            # Use standard pagination traversal when JS rendering is available
            pagination_urls = self._find_pagination(first_page_html)
            logger.info(f"Found {len(pagination_urls)} pages to scrape")
            
            if max_pages:
                pagination_urls = pagination_urls[:max_pages]
            
            for idx, page_url in enumerate(tqdm(pagination_urls, desc="Scraping pages")):
                if idx == 0:
                    listing_pages.append(first_page_html)
                    continue
                logger.info(f"Scraping page: {page_url}")
                page_html = self._get_page_content(page_url)
                if page_html:
                    listing_pages.append(page_html)
                else:
                    logger.warning(f"Failed to fetch page: {page_url}")
                time.sleep(self.delay)
        else:
            # Use AJAX fragments to capture lazy-loaded products
            listing_pages.append(first_page_html)
            ajax_fragments = self._fetch_ajax_product_fragments()
            if max_pages:
                ajax_fragments = ajax_fragments[:max_pages]
            listing_pages.extend(ajax_fragments)
            logger.info(f"Collected {len(listing_pages)} listing segments (including AJAX fragments)")
        
        # Extract product URLs from each listing page/fragment
        for listing_html in listing_pages:
            products_on_page = self._parse_product_listing(listing_html)
            
            for product_info in products_on_page:
                product_url = product_info['url']
                if product_url not in product_urls:
                    product_urls.add(product_url)
                    
                    logger.info(f"Scraping product: {product_url}")
                    product_html = self._get_page_content(product_url)
                    
                    if product_html:
                        product = self._extract_product_details(product_html, product_url)
                        if product.get('name'):
                            all_products.append(product)
                            logger.info(f"Extracted product: {product['name']}")
                        else:
                            logger.warning(f"Failed to extract product name from {product_url}")
                    
                    time.sleep(self.delay)
        
        logger.info(f"Scraped {len(all_products)} products total")
        return all_products
    
    def validate_product(self, product: Dict[str, any]) -> bool:
        """
        Validate product data
        
        Args:
            product: Product dictionary
            
        Returns:
            True if valid, False otherwise
        """
        is_valid, errors = ProductValidator.validate_product(product)
        if not is_valid:
            logger.warning(f"Product validation failed: {', '.join(errors)}")
        return is_valid
    
    def save_products(self, products: List[Dict[str, any]], filename: Optional[str] = None):
        """
        Save scraped products to JSON file
        
        Args:
            products: List of product dictionaries
            filename: Output filename (defaults to timestamped filename)
        """
        # Clean and validate products
        cleaned_products = [ProductValidator.clean_product(p) for p in products]
        valid_products = [p for p in cleaned_products if self.validate_product(p)]
        
        # Get validation results
        validation_results = ProductValidator.validate_products(products)
        logger.info(f"Validation results: {validation_results['valid']} valid, {validation_results['invalid']} invalid out of {validation_results['total']} total")
        
        if validation_results['invalid'] > 0:
            logger.warning(f"Found {validation_results['invalid']} invalid products:")
            for error in validation_results['errors'][:5]:  # Show first 5 errors
                logger.warning(f"  - {error['product']}: {', '.join(error['errors'])}")
        
        logger.info(f"Saving {len(valid_products)} valid products (out of {len(products)} total)")
        
        # Generate filename
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"products_{timestamp}.json"
        
        # Ensure data directory exists
        output_path = settings.DATA_RAW_PATH / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save to JSON
        output_data = {
            'scraped_at': datetime.now().isoformat(),
            'total_products': len(valid_products),
            'source_url': self.base_url,
            'validation_results': validation_results,
            'products': valid_products,
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved products to {output_path}")
        return output_path

