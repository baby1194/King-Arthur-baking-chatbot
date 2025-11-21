"""
Simple script to test RAG functionality
Just run: python scripts/test_rag.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agent.rag import RAGSystem
from loguru import logger


def main():
    """Test RAG with sample queries"""
    
    logger.info("Initializing RAG system...")
    rag = RAGSystem()
    
    # Test queries
    test_queries = [
        "What chocolate cake mixes do you have?",
        "Do you have any gluten-free products?",
        "Tell me about bagel mixes",
        "What's the price of the gingerbread mix?",
        "I'm looking for something with butterscotch flavor"
    ]
    
    logger.info("\n" + "=" * 60)
    logger.info("Testing RAG queries:")
    logger.info("=" * 60)
    
    for i, query in enumerate(test_queries, 1):
        logger.info(f"\n{'='*60}")
        logger.info(f"Query {i}: {query}")
        logger.info("="*60)
        
        result = rag.query(query)
        
        logger.info(f"\nAnswer:")
        logger.info(result['answer'])
        
        if result.get('sources'):
            logger.info(f"\nSources ({len(result['sources'])} products):")
            for j, source in enumerate(result['sources'], 1):
                logger.info(f"  {j}. {source.get('name', 'Unknown')} (SKU: {source.get('sku', 'N/A')}, Price: {source.get('price', 'N/A')})")
        else:
            logger.info("\nNo sources found")
    
    logger.info("\n" + "=" * 60)
    logger.info("✓ RAG test complete!")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

