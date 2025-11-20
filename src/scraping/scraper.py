import json
import re
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Any
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from loguru import logger
from playwright.sync_api import sync_playwright, Browser, Page, TimeoutError as PlaywrightTimeoutError
from tqdm import tqdm

from config.settings import settings
from .validators import ProductValidator


class KingArthurScraper:
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        delay: Optional[float] = None,
        timeout: Optional[int] = None,
    ):
        self.base_url = base_url or settings.SCRAPING_BASE_URL
        self.delay = delay or settings.SCRAPING_DELAY
        self.timeout = timeout or settings.SCRAPING_TIMEOUT
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        
    def __enter__(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=True)
        self.page = self.browser.new_page()
        self.page.set_default_timeout(self.timeout * 1000)
        self.page.set_extra_http_headers({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            self.browser.close()
        playwright = getattr(self, 'playwright', None)
        if playwright:
            playwright.stop()
    
    def _sanitize_filename(self, name: str) -> str:
        """Sanitize product name to create a valid filename"""
        # Remove or replace invalid filename characters
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', name)
        sanitized = re.sub(r'\s+', '_', sanitized)
        sanitized = sanitized.strip('._')
        # Limit length to avoid filesystem issues
        if len(sanitized) > 200:
            sanitized = sanitized[:200]
        return sanitized or "product"
    
    def _get_page_content(self, url: str) -> List[Dict[str, str]]:
        """
        Get page content, parse products, save to JSON, and visit each product page.
        Returns array of product name, product link, and product HTML file path.
        """
        if not self.page:
            logger.error("Playwright page not initialized")
            return []
        
        products_data = []
        products_json_path = settings.DATA_RAW_PATH / "products_list.json"
        products_dir = settings.DATA_RAW_PATH / "product_pages"
        products_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            # Load or fetch the main products page
            main_page_path = settings.DATA_RAW_PATH / "all_products.html"
            if main_page_path.exists():
                logger.info(f"Loading existing HTML from {main_page_path}")
                html = main_page_path.read_text(encoding='utf-8')
            else:
                logger.info(f"Fetching products page from {url}")
                self.page.goto(url)
                self.page.evaluate('''
                    async () => {
                        const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
                        for (let i = 0; i < 20; i++) {
                            window.scrollTo(0, document.body.scrollHeight);
                            await delay(1000);
                        }
                    }
                ''')
                self.page.wait_for_load_state('networkidle')
                html = self.page.content()
                main_page_path.parent.mkdir(parents=True, exist_ok=True)
                with open(main_page_path, 'w', encoding='utf-8') as f:
                    f.write(html)
                logger.info(f"Saved HTML of all products to {main_page_path}")
            
            # Parse products from the HTML
            soup = BeautifulSoup(html, 'lxml')
            product_grid = soup.select_one('ul.productGrid')
            
            if not product_grid:
                logger.warning("No product grid found with class 'productGrid'")
                return []
            
            product_items = product_grid.select('li.product')
            logger.info(f"Found {len(product_items)} products")
            
            # Extract product information
            products_list = []
            for item in product_items:
                link_tag = item.select_one('a')
                if not link_tag:
                    continue
                
                product_name = link_tag.get('data-name', '').strip()
                product_link = link_tag.get('href', '').strip()
                
                if not product_name or not product_link:
                    logger.warning(f"Skipping product with missing name or link: {item}")
                    continue
                
                products_list.append({
                    'name': product_name,
                    'link': product_link
                })
            
            # Save products list to JSON
            products_json_data = {
                'scraped_at': datetime.now().isoformat(),
                'source_url': url,
                'total_products': len(products_list),
                'products': products_list
            }
            
            with open(products_json_path, 'w', encoding='utf-8') as f:
                json.dump(products_json_data, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved products list to {products_json_path}")
            
            # Visit each product page and save HTML
            logger.info(f"Visiting {len(products_list)} product pages...")
            
            for idx, product in enumerate(tqdm(products_list, desc="Scraping product pages")):
                # Create safe filename from product name
                safe_name = self._sanitize_filename(product['name'])
                product_html_path = products_dir / f"{idx+1:04d}_{safe_name}.html"
                
                # Check if file already exists and skip if it does
                if product_html_path.exists():
                    logger.debug(f"Skipping {product['name']} - file already exists: {product_html_path}")
                    products_data.append({
                        'name': product['name'],
                        'link': product['link'],
                        'html_file_path': str(product_html_path)
                    })
                    continue
                
                try:
                    # Visit product page using Playwright
                    self.page.goto(product['link'])
                    self.page.wait_for_load_state('networkidle')
                    
                    product_html = self.page.content()
                    
                    # Save product HTML
                    with open(product_html_path, 'w', encoding='utf-8') as f:
                        f.write(product_html)
                    
                    products_data.append({
                        'name': product['name'],
                        'link': product['link'],
                        'html_file_path': str(product_html_path)
                    })
                    
                except PlaywrightTimeoutError as e:
                    logger.error(f"Timeout visiting product {product['name']}: {e}")
                    products_data.append({
                        'name': product['name'],
                        'link': product['link'],
                        'html_file_path': None
                    })
                except Exception as e:
                    logger.error(f"Error visiting product {product['name']}: {e}")
                    products_data.append({
                        'name': product['name'],
                        'link': product['link'],
                        'html_file_path': None
                    })
            
            logger.info(f"Successfully scraped {len([p for p in products_data if p['html_file_path']])} product pages")
            return products_data
            
        except PlaywrightTimeoutError as e:
            logger.error(f"Playwright timeout for {url}: {e}")
            return []
        except Exception as e:
            logger.error(f"Error in _get_page_content for {url}: {e}")
            return []
    
 
    def scrape_all_products(self, max_pages: Optional[int] = None) -> List[Dict[str, Any]]:
        logger.info(f"Starting to scrape products from {self.base_url}")
        if not self.page:
            logger.error("Playwright page not initialized")
            return []
        
        try:
            products_data = self._get_page_content(self.base_url)
            if not products_data:
                logger.error("Failed to get products data")
                return []
            
            logger.info(f"Successfully scraped {len(products_data)} products")
            return products_data
        except Exception as e:
            logger.error(f"Error in scrape_all_products: {e}")
            return []
    
    
    def save_products(self, products: List[Dict[str, Any]], filename: Optional[str] = None):
        
        filename = f"products.json"
        
        output_path = settings.DATA_RAW_PATH / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        output_data = {
            'scraped_at': datetime.now().isoformat(),
            'total_products': len(products),
            'source_url': self.base_url,
            'products': products,
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved products to {output_path}")
        return output_path
    
    def _extract_product_details_from_html(self, html_file_path: str) -> Dict[str, Any]:
        """
        Extract product details from saved HTML file.
        Extracts: SKU, price, description title, description content, and ingredients.
        """
        if not html_file_path:
            logger.warning(f"HTML file path is empty")
            return {}
        
        # Resolve path - handle both relative and absolute paths
        # Normalize path separators (handle Windows backslashes)
        normalized_path = html_file_path.replace('\\', '/')
        html_path = Path(normalized_path)
        if not html_path.is_absolute():
            # Try relative to workspace root (assuming we're in project root)
            workspace_root = Path(__file__).parent.parent.parent
            html_path = workspace_root / normalized_path
        
        if not html_path.exists():
            logger.warning(f"HTML file not found: {html_path}")
            return {}
        
        try:
            with open(html_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'lxml')
            details = {}
            
            # Extract SKU from div.product-sku
            sku_div = soup.select_one('div.product-sku')
            if sku_div:
                sku_text = sku_div.get_text(strip=True)
                # Remove # if present
                sku = sku_text.lstrip('#').strip()
                details['sku'] = sku
            
            # Extract price from span.orig-price
            price_span = soup.select_one('span.orig-price')
            if price_span:
                price_text = price_span.get_text(strip=True)
                details['price'] = price_text
            
            # Extract description from div#tab-description
            tab_description = soup.select_one('div#tab-description')
            if tab_description:
                tab_content_left = tab_description.select_one('div.tab-content-left')
                if tab_content_left:
                    # Get first h3 (description title)
                    h3_tag = tab_content_left.select_one('h3')
                    if h3_tag:
                        details['description_title'] = h3_tag.get_text(strip=True)
                    
                    # Get first p after h3 (description content)
                    if h3_tag:
                        # Find the first p tag that comes after h3
                        next_p = h3_tag.find_next_sibling('p')
                        if next_p:
                            details['description_content'] = next_p.get_text(strip=True)
                    else:
                        # If no h3, get first p
                        first_p = tab_content_left.select_one('p')
                        if first_p:
                            details['description_content'] = first_p.get_text(strip=True)
            
            # Extract ingredients from div.ingredients-html as a single string
            ingredients_html = soup.select_one('div.ingredients-html')
            if ingredients_html:
                # Collect p tags that should be included
                valid_p_tags = []
                
                # Find the h3 tag with "Contains" text
                contains_h3 = None
                for h3 in ingredients_html.select('h3'):
                    if h3.get_text(strip=True) == 'Contains':
                        contains_h3 = h3
                        break
                
                # Get all elements in document order (h3 and p tags)
                all_elements = ingredients_html.find_all(['h3', 'p'])
                
                # Track if we've encountered the "Contains" h3
                seen_contains = False
                
                for element in all_elements:
                    if element.name == 'h3':
                        # Check if this is the "Contains" h3
                        if element.get_text(strip=True) == 'Contains':
                            seen_contains = True
                            # Skip all p tags after this
                            continue
                    
                    elif element.name == 'p':
                        p_text = element.get_text(strip=True)
                        
                        # Stop if we encounter the "For information..." paragraph
                        if p_text.startswith('For information on allergens and cross-contact prevention'):
                            break
                        
                        # Only include p tags if we haven't seen the "Contains" h3 yet
                        if not seen_contains and p_text:
                            valid_p_tags.append(p_text)
                
                # Concatenate all valid p tags
                if valid_p_tags:
                    ingredients_text = ' '.join(valid_p_tags)
                    details['ingredients'] = ingredients_text
            
            return details
            
        except Exception as e:
            logger.error(f"Error extracting details from {html_path}: {e}", exc_info=True)
            return {}
    
    def extract_all_product_details(self, products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract product details from HTML files for all products.
        Updates products list with extracted details.
        """
        logger.info(f"Extracting product details from HTML files for {len(products)} products")
        
        updated_products = []
        for product in tqdm(products, desc="Extracting product details"):
            html_file_path = product.get('html_file_path')
            if html_file_path:
                details = self._extract_product_details_from_html(html_file_path)
                # Merge extracted details into product dict
                updated_product = {**product, **details}
                updated_products.append(updated_product)
            else:
                logger.warning(f"No HTML file path for product: {product.get('name')}")
                updated_products.append(product)
        
        logger.info(f"Successfully extracted details for {len(updated_products)} products")
        return updated_products
    
    def get_product_details(self, products: List[Dict[str, Any]]):
        logger.info(f"Getting product details for {len(products)} products")
        for product in products:
            logger.info(f"Getting product details for {product['name']}")
            product_details = self._get_product_details(product['link'])
            logger.info(f"Product details: {product_details}")
            return product_details

