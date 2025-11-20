"""
Script to set up database schema and load scraped data
"""

import sys
import json
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import settings
from src.database import DatabaseManager, VectorStoreManager
from loguru import logger


def load_products_from_json(json_path: str) -> dict:
    """
    Load products data from JSON file
    
    Args:
        json_path: Path to products.json file
        
    Returns:
        Dictionary with products data
    """
    json_file = Path(json_path)
    
    if not json_file.exists():
        raise FileNotFoundError(f"Products file not found: {json_path}")
    
    logger.info(f"Loading products from: {json_path}")
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    logger.info(f"Loaded {data.get('total_products', 0)} products")
    return data


def setup_database(load_data: bool = True, reset: bool = False):
    """
    Set up database schema and optionally load data
    
    Args:
        load_data: Whether to load data from products.json
        reset: Whether to reset existing database
    """
    logger.info("=" * 60)
    logger.info("Setting up database...")
    logger.info("=" * 60)
    
    # Initialize database manager
    db_manager = DatabaseManager(settings.DATABASE_PATH)
    
    try:
        db_manager.connect()
        
        # Reset database if requested
        if reset:
            logger.warning("Resetting database (dropping all tables)...")
            db_manager.drop_tables()
        
        # Create tables
        logger.info("Creating database tables...")
        db_manager.create_tables()
        
        # Load data from products.json if requested
        if load_data:
            products_json_path = settings.DATA_RAW_PATH / "products.json"
            
            if products_json_path.exists():
                logger.info(f"Loading products from: {products_json_path}")
                data = load_products_from_json(str(products_json_path))
                
                products = data.get('products', [])
                scraped_at = data.get('scraped_at')
                
                if products:
                    logger.info(f"Inserting {len(products)} products into database...")
                    db_manager.insert_products_batch(products, scraped_at=scraped_at)
                    
                    # Verify insertion
                    count = db_manager.get_product_count()
                    logger.info(f"✓ Database setup complete! Total products: {count}")
                else:
                    logger.warning("No products found in JSON file")
            else:
                logger.warning(f"Products file not found: {products_json_path}")
                logger.info("Database tables created, but no data loaded")
        else:
            logger.info("Database tables created (data loading skipped)")
        
        # Display summary
        count = db_manager.get_product_count()
        logger.info(f"\nDatabase Summary:")
        logger.info(f"  - Database path: {settings.DATABASE_PATH}")
        logger.info(f"  - Total products: {count}")
        
    except Exception as e:
        logger.error(f"Error setting up database: {e}")
        raise
    finally:
        db_manager.disconnect()


def setup_vector_store(reset: bool = False):
    """
    Set up vector store (ChromaDB)
    
    Args:
        reset: Whether to reset existing vector store
    """
    logger.info("=" * 60)
    logger.info("Setting up vector store...")
    logger.info("=" * 60)
    
    try:
        vector_store = VectorStoreManager(
            persist_directory=settings.VECTOR_DB_PATH,
            collection_name="products"
        )
        
        if reset:
            logger.warning("Resetting vector store collection...")
            vector_store.reset_collection()
        
        count = vector_store.get_count()
        logger.info(f"✓ Vector store ready! Current embeddings: {count}")
        logger.info(f"  - Vector DB path: {settings.VECTOR_DB_PATH}")
        logger.info(f"  - Collection: products")
        
    except Exception as e:
        logger.error(f"Error setting up vector store: {e}")
        raise


def main():
    """Main function to set up database"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Set up database and load product data")
    parser.add_argument(
        "--no-data",
        action="store_true",
        help="Skip loading data from products.json"
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset database (drop tables and start fresh)"
    )
    parser.add_argument(
        "--vector-only",
        action="store_true",
        help="Only set up vector store (skip SQLite database)"
    )
    parser.add_argument(
        "--sqlite-only",
        action="store_true",
        help="Only set up SQLite database (skip vector store)"
    )
    
    args = parser.parse_args()
    
    try:
        # Set up SQLite database
        if not args.vector_only:
            setup_database(load_data=not args.no_data, reset=args.reset)
        
        # Set up vector store
        if not args.sqlite_only:
            setup_vector_store(reset=args.reset)
        
        logger.info("\n" + "=" * 60)
        logger.info("✓ Database setup completed successfully!")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"\n✗ Database setup failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

