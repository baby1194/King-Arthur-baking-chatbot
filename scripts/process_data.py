import sys
from pathlib import Path
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import settings
from src.database import DatabaseManager, VectorStoreManager
from src.database.embeddings import EmbeddingGenerator
from loguru import logger


def main():
    """Process products from database and generate embeddings"""
    
    logger.info("Processing products and generating embeddings...")
    
    # Get all products from database
    db_manager = DatabaseManager(settings.DATABASE_PATH)
    db_manager.connect()
    products = db_manager.get_all_products()
    db_manager.disconnect()
    
    if not products:
        logger.warning("No products found in database. Run setup_database.py first.")
        return
    
    logger.info(f"Found {len(products)} products to process")
    
    # Initialize embedding generator and vector store
    embedding_gen = EmbeddingGenerator()
    vector_store = VectorStoreManager(
        persist_directory=settings.VECTOR_DB_PATH,
        collection_name="products"
    )
    
    # Check existing embeddings
    existing_count = vector_store.get_count()
    if existing_count > 0:
        logger.info(f"Found {existing_count} existing embeddings")
        logger.info("Skipping - embeddings already exist. Delete vector_db folder to regenerate.")
        return
    
    # Process products in batches
    batch_size = 50
    all_ids = []
    all_texts = []
    all_metadatas = []
    
    logger.info("Preparing product texts...")
    for product in tqdm(products, desc="Preparing"):
        product_id = f"product_{product['id']}"
        product_text = embedding_gen.create_product_text(product)
        
        # Prepare metadata - ChromaDB doesn't accept None values
        metadata = {
            "product_id": str(product['id']) if product.get('id') is not None else '',
            "sku": str(product.get('sku', '')) if product.get('sku') is not None else '',
            "name": str(product.get('name', '')) if product.get('name') is not None else '',
            "price": str(product.get('price', '')) if product.get('price') is not None else '',
        }
        # Remove any None values (shouldn't happen after conversion, but just in case)
        metadata = {k: v for k, v in metadata.items() if v is not None}
        
        all_ids.append(product_id)
        all_texts.append(product_text)
        all_metadatas.append(metadata)
    
    # Generate embeddings in batches
    logger.info("Generating embeddings...")
    all_embeddings = embedding_gen.generate_embeddings_batch(all_texts, batch_size=batch_size)
    
    # Store in vector database
    logger.info("Storing embeddings in vector database...")
    vector_store.add_embeddings(
        ids=all_ids,
        embeddings=all_embeddings,
        metadatas=all_metadatas,
        documents=all_texts
    )
    
    final_count = vector_store.get_count()
    logger.info(f"\n✓ Processing complete! {final_count} embeddings stored")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Processing failed: {e}")
        sys.exit(1)

