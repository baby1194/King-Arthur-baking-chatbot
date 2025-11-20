import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import settings
from src.database import DatabaseManager, VectorStoreManager
from loguru import logger


def main():
    db_manager = DatabaseManager(settings.DATABASE_PATH)
    db_manager.connect()
    db_manager.create_tables()
    
    # Load products from JSON
    products_json = settings.DATA_RAW_PATH / "products.json"
    if products_json.exists():
        logger.info(f"Loading products from {products_json}...")
        with open(products_json, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        products = data.get('products', [])
        scraped_at = data.get('scraped_at')
        
        if products:
            db_manager.insert_products_batch(products, scraped_at=scraped_at)
            count = db_manager.get_product_count()
            logger.info(f"✓ Loaded {count} products into database")
        else:
            logger.warning("No products found in JSON file")
    else:
        logger.warning(f"Products file not found: {products_json}")
    
    db_manager.disconnect()
    
    # Set up vector store
    logger.info("Setting up vector store...")
    vector_store = VectorStoreManager(
        persist_directory=settings.VECTOR_DB_PATH,
        collection_name="products"
    )
    logger.info(f"✓ Vector store ready ({vector_store.get_count()} embeddings)")
    
    logger.info("\n✓ Database setup complete!")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Setup failed: {e}")
        sys.exit(1)

