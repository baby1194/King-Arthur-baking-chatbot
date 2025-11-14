# Scraper Usage Guide

## Quick Start

### 1. Test Website Structure
Before scraping, analyze the website structure:
```bash
python scripts/test_scraper.py --analyze
```
This will:
- Fetch the first page
- Analyze the HTML structure
- Save a sample HTML file to `data/raw/website_sample.html`
- Test product extraction
- Test pagination detection

### 2. Test Single Product
Test scraping a single product:
```bash
python scripts/test_scraper.py --test-product
```
This will:
- Find the first product on the listing page
- Scrape its details
- Save a sample product to `data/raw/sample_product.json`

### 3. Scrape Products
Start with a small test:
```bash
# Scrape just 1 page (for testing)
python scripts/scrape_data.py --max-pages 1

# Scrape all pages (full scrape)
python scripts/scrape_data.py
```

## Command Line Options

### scrape_data.py
```bash
python scripts/scrape_data.py [OPTIONS]

Options:
  --max-pages N        Maximum number of pages to scrape (default: all)
  --output FILENAME    Output filename (default: auto-generated)
  --no-playwright      Use requests instead of Playwright
  --delay SECONDS      Delay between requests in seconds (default: from settings)
  -h, --help           Show help message
```

### test_scraper.py
```bash
python scripts/test_scraper.py [OPTIONS]

Options:
  --analyze            Analyze website structure
  --test-product       Test single product scraping
  -h, --help           Show help message
```

## Examples

### Basic Scraping
```bash
# Scrape all products using Playwright
python scripts/scrape_data.py
```

### Limited Scraping (Testing)
```bash
# Scrape only first page
python scripts/scrape_data.py --max-pages 1

# Scrape first 5 pages
python scripts/scrape_data.py --max-pages 5
```

### Custom Configuration
```bash
# Use requests instead of Playwright (faster, but may miss JS content)
python scripts/scrape_data.py --no-playwright

# Custom delay between requests
python scripts/scrape_data.py --delay 2.0

# Custom output filename
python scripts/scrape_data.py --output my_products.json
```

### Combined Options
```bash
# Scrape first 3 pages with 2 second delay
python scripts/scrape_data.py --max-pages 3 --delay 2.0

# Scrape using requests with custom output
python scripts/scrape_data.py --no-playwright --output products.json
```

## Output

### Output Location
Scraped data is saved to: `data/raw/products_YYYYMMDD_HHMMSS.json`

### Output Format
```json
{
  "scraped_at": "2024-01-01T00:00:00",
  "total_products": 10,
  "source_url": "https://shop.kingarthurbaking.com/mixes",
  "validation_results": {
    "total": 10,
    "valid": 10,
    "invalid": 0,
    "errors": []
  },
  "products": [
    {
      "url": "https://...",
      "name": "Product Name",
      "description": "Product description",
      "price": "19.99",
      "sku": "SKU123",
      "images": ["https://..."],
      "category": "Mixes",
      "availability": "In Stock",
      "scraped_at": "2024-01-01T00:00:00"
    }
  ]
}
```

## Troubleshooting

### No Products Found
If no products are found:
1. Check if the website structure has changed
2. Run `python scripts/test_scraper.py --analyze` to analyze structure
3. Check the saved HTML file in `data/raw/website_sample.html`
4. Update selectors in `src/scraping/scraper.py` if needed

### Playwright Errors
If Playwright fails:
1. Install Playwright browsers: `playwright install`
2. Try using `--no-playwright` flag to use requests instead
3. Check if the website requires JavaScript rendering

### Rate Limiting
If you're getting rate limited:
1. Increase the delay: `--delay 3.0`
2. Update `SCRAPING_DELAY` in `.env` file
3. Reduce the number of pages scraped at once

### Missing Data
If product data is missing:
1. Check if selectors need updating
2. Run `python scripts/test_scraper.py --test-product` to test
3. Check the saved sample product in `data/raw/sample_product.json`
4. Update extraction logic in `src/scraping/scraper.py` if needed

## Configuration

### Environment Variables
Update `.env` file:
```env
SCRAPING_BASE_URL=https://shop.kingarthurbaking.com/mixes
SCRAPING_DELAY=1.0
SCRAPING_TIMEOUT=30
DATA_RAW_PATH=data/raw
```

### Settings
Settings are loaded from `config/settings.py`:
- Can be overridden via command line arguments
- Can be overridden via environment variables
- Defaults are provided in settings.py

## Next Steps

1. **Test the scraper** with the actual website
2. **Refine selectors** if needed based on website structure
3. **Adjust delays** if rate limiting occurs
4. **Verify data quality** in the output JSON files
5. **Proceed to Step 3** once scraping is working correctly

## Notes

- The scraper is designed to be flexible and work with various website structures
- Selectors may need to be refined based on the actual website structure
- The scraper includes comprehensive error handling and logging
- Data validation ensures only valid products are saved
- The scraper supports both Playwright and requests for flexibility




