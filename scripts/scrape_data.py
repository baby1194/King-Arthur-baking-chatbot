"""
Script to scrape product data from King Arthur Baking website
"""

import sys
from pathlib import Path
import argparse

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.scraping.scraper import KingArthurScraper
from config.settings import settings
from loguru import logger

def main():
    """Main function to run scraper"""
    parser = argparse.ArgumentParser(description="Scrape products from King Arthur Baking")
    parser.add_argument(
        '--max-pages',
        type=int,
        default=None,
        help='Maximum number of pages to scrape (default: all)'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Output filename (default: auto-generated)'
    )
    parser.add_argument(
        '--no-playwright',
        action='store_true',
        help='Use requests instead of Playwright'
    )
    parser.add_argument(
        '--delay',
        type=float,
        default=None,
        help='Delay between requests in seconds (default: from settings)'
    )
    
    args = parser.parse_args()
    
    logger.info("Starting scraper...")
    logger.info(f"Target URL: {settings.SCRAPING_BASE_URL}")
    logger.info(f"Use Playwright: {not args.no_playwright}")
    
    try:
        # Initialize scraper
        with KingArthurScraper(
            use_playwright=not args.no_playwright,
            delay=args.delay
        ) as scraper:
            # Scrape products
            products = scraper.scrape_all_products(max_pages=args.max_pages)
            
            if products:
                # Save scraped data
                output_path = scraper.save_products(products, filename=args.output)
                logger.info(f"✅ Successfully scraped {len(products)} products")
                logger.info(f"✅ Data saved to: {output_path}")
            else:
                logger.warning("No products were scraped")
        
        logger.info("Scraping completed!")
        
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error during scraping: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()

