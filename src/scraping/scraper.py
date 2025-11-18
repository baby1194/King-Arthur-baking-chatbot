import json
import re
import time
from datetime import datetime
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
    
    def _get_page_content(self, url: str) -> Optional[str]:
        file_path = settings.DATA_RAW_PATH / "all_products.html"
        if file_path:
            html = file_path.read_text(encoding='utf-8')
            return html

        if not self.page:
            logger.error("Playwright page not initialized")
            return None
            
        try:
            self.page.goto(self.base_url)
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
            output_path = settings.DATA_RAW_PATH / "all_products.html"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html)
            logger.info(f"Saved HTML of all products to {output_path}")
            return html
        except PlaywrightTimeoutError as e:
            logger.error(f"Playwright timeout for {url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Playwright error for {url}: {e}")
            return None
    
 
    def scrape_all_products(self, max_pages: Optional[int] = None) -> List[Dict[str, Any]]:
        logger.info(f"Starting to scrape products from {self.base_url}")
        all_products = []
        product_urls = set()
        if not self.page:
            logger.error("Playwright page not initialized")
            return []
        try:
            html = self._get_page_content(self.base_url)
            if not html:
                logger.error("Failed to get page content")
                return []
            soup = BeautifulSoup(html, 'lxml')
            product_links = soup.select('a.product-link')
            for link in product_links:
                product_urls.add(link['href'])
        except PlaywrightTimeoutError as e:
            logger.error(f"Playwright timeout for {self.base_url}: {e}")
            return []
        except Exception as e:
            logger.error(f"Playwright error for {self.base_url}: {e}")
            return []
        
        return all_products
    
    
    def save_products(self, products: List[Dict[str, Any]], filename: Optional[str] = None):
        cleaned_products = [ProductValidator.clean_product(p) for p in products]
        valid_products = [p for p in cleaned_products if self.validate_product(p)]
        
        validation_results = ProductValidator.validate_products(products)
        logger.info(f"Validation results: {validation_results['valid']} valid, {validation_results['invalid']} invalid out of {validation_results['total']} total")
        
        if validation_results['invalid'] > 0:
            logger.warning(f"Found {validation_results['invalid']} invalid products:")
            for error in validation_results['errors'][:5]:  # Show first 5 errors
                logger.warning(f"  - {error['product']}: {', '.join(error['errors'])}")
        
        logger.info(f"Saving {len(valid_products)} valid products (out of {len(products)} total)")
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"products_{timestamp}.json"
        
        output_path = settings.DATA_RAW_PATH / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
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

