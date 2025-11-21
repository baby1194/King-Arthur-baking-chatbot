"""
Simple script to test vector search functionality
Just run: python scripts/test_vector_search.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import settings
from src.database import VectorStoreManager
from src.database.embeddings import EmbeddingGenerator
from loguru import logger


def main():
    """Test vector search with sample queries"""
    
    logger.info("Testing vector search...")
    
    # Initialize components
    embedding_gen = EmbeddingGenerator()
    vector_store = VectorStoreManager(
        persist_directory=settings.VECTOR_DB_PATH,
        collection_name="products"
    )
    
    # Check if embeddings exist
    count = vector_store.get_count()
    if count == 0:
        logger.error("No embeddings found! Run process_data.py first.")
        return
    
    logger.info(f"Found {count} embeddings in vector store")
    
    # Test queries
    test_queries = [
        # "chocolate cake mix",
        # "bagel mix",
        # "gluten free",
        # "pretzel",
        # "gingerbread",
        "Cinnamon Flakes",
        "perfect addition to your holiday brunch"
    ]
    
    logger.info("\n" + "=" * 60)
    logger.info("Testing vector search queries:")
    logger.info("=" * 60)
    
    for query in test_queries:
        logger.info(f"\nQuery: '{query}'")
        
        # Generate query embedding
        query_embedding = embedding_gen.generate_embedding(query)
        
        # Search
        results = vector_store.query(
            query_embeddings=[query_embedding],
            n_results=3
        )
        
        # Display results
        if results.get('ids') and len(results['ids'][0]) > 0:
            for i, (product_id, metadata, distance) in enumerate(zip(
                results['ids'][0],
                results['metadatas'][0],
                results['distances'][0]
            ), 1):
                logger.info(f"  {i}. {metadata.get('name', 'Unknown')} (SKU: {metadata.get('sku', 'N/A')}, Distance: {distance:.4f})")
        else:
            logger.warning("  No results found")
    
    logger.info("\n" + "=" * 60)
    logger.info("✓ Vector search test complete!")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Test failed: {e}")
        sys.exit(1)

