"""
Test script to analyze website structure and test scraper
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.scraping.scraper import KingArthurScraper
from config.settings import settings
from loguru import logger
from bs4 import BeautifulSoup


def analyze_website_structure():
    """Analyze the website structure to understand selectors"""
    logger.info("Analyzing website structure...")
    logger.info(f"Target URL: {settings.SCRAPING_BASE_URL}")
    
    try:
        with KingArthurScraper(use_playwright=False) as scraper:
            # Get first page
            html = scraper._get_page_content(scraper.base_url)
            
            if html:
                soup = BeautifulSoup(html, 'lxml')
                
                # Save HTML for inspection
                output_path = settings.DATA_RAW_PATH / "website_sample.html"
                output_path.parent.mkdir(parents=True, exist_ok=True)
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(html)
                logger.info(f"Saved HTML sample to {output_path}")
                
                # Analyze structure
                logger.info("Analyzing page structure...")
                
                # Look for product links
                all_links = soup.find_all('a', href=True)
                product_links = [link for link in all_links if 'product' in link.get('href', '').lower()]
                
                logger.info(f"Found {len(product_links)} potential product links")
                if product_links:
                    logger.info("Sample product links:")
                    for link in product_links[:5]:
                        logger.info(f"  - {link.get('href')}: {link.get_text(strip=True)[:50]}")
                
                # Look for common e-commerce patterns
                logger.info("\nAnalyzing common patterns...")
                
                # Check for product cards
                product_selectors = [
                    '.product',
                    '.product-item',
                    '.product-card',
                    '[data-product]',
                    '[class*="product"]',
                ]
                
                for selector in product_selectors:
                    elements = soup.select(selector)
                    if elements:
                        logger.info(f"Found {len(elements)} elements with selector: {selector}")
                
                # Check for pagination
                pagination_selectors = [
                    '.pagination',
                    '.pager',
                    '[class*="pagination"]',
                    '[class*="pager"]',
                ]
                
                for selector in pagination_selectors:
                    elements = soup.select(selector)
                    if elements:
                        logger.info(f"Found pagination with selector: {selector}")
                        # Get pagination links
                        pagination_links = elements[0].find_all('a', href=True)
                        logger.info(f"  Found {len(pagination_links)} pagination links")
                
                # Try to extract products using the scraper's method
                logger.info("\nTesting product extraction...")
                products = scraper._parse_product_listing(html)
                logger.info(f"Extracted {len(products)} products from listing page")
                
                if products:
                    logger.info("Sample products:")
                    for product in products[:3]:
                        logger.info(f"  - {product.get('title', 'N/A')}: {product.get('url', 'N/A')}")
                
                # Test pagination detection
                logger.info("\nTesting pagination detection...")
                pagination_urls = scraper._find_pagination(html)
                logger.info(f"Found {len(pagination_urls)} pagination URLs")
                
    except Exception as e:
        logger.error(f"Error analyzing website: {e}", exc_info=True)


def test_single_product_scraping():
    """Test scraping a single product page"""
    logger.info("Testing single product scraping...")
    
    # You can modify this URL to test with a specific product
    test_url = settings.SCRAPING_BASE_URL
    
    try:
        with KingArthurScraper(use_playwright=False) as scraper:
            # First get listing page to find a product URL
            html = scraper._get_page_content(test_url)
            if html:
                products = scraper._parse_product_listing(html)
                if products:
                    # Test scraping first product
                    product_url = products[0]['url']
                    logger.info(f"Testing product: {product_url}")
                    
                    product_html = scraper._get_page_content(product_url)
                    if product_html:
                        product = scraper._extract_product_details(product_html, product_url)
                        logger.info(f"Extracted product: {product.get('name', 'N/A')}")
                        logger.info(f"  Price: {product.get('price', 'N/A')}")
                        logger.info(f"  SKU: {product.get('sku', 'N/A')}")
                        logger.info(f"  Images: {len(product.get('images', []))}")
                        logger.info(f"  Description length: {len(product.get('description', ''))}")
                        
                        # Save sample product
                        import json
                        output_path = settings.DATA_RAW_PATH / "sample_product.json"
                        with open(output_path, 'w', encoding='utf-8') as f:
                            json.dump(product, f, indent=2, ensure_ascii=False)
                        logger.info(f"Saved sample product to {output_path}")
                else:
                    logger.warning("No products found on listing page")
    except Exception as e:
        logger.error(f"Error testing product scraping: {e}", exc_info=True)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Test scraper")
    parser.add_argument(
        '--analyze',
        action='store_true',
        help='Analyze website structure'
    )
    parser.add_argument(
        '--test-product',
        action='store_true',
        help='Test single product scraping'
    )
    
    args = parser.parse_args()
    
    if args.analyze:
        analyze_website_structure()
    elif args.test_product:
        test_single_product_scraping()
    else:
        # Run both by default
        analyze_website_structure()
        print("\n" + "="*60 + "\n")
        test_single_product_scraping()




