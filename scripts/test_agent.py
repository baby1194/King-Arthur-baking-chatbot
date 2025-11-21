"""
Simple script to test LangGraph agent
Just run: python scripts/test_agent.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agent.agent import ProductAgent
from loguru import logger


def main():
    """Test agent with sample queries"""
    
    logger.info("Initializing LangGraph agent...")
    agent = ProductAgent()
    
    # Test queries - some simple, some requiring reasoning
    test_queries = [
        "What chocolate cake mixes do you have?",
        # "Compare the chocolate cake mixes",
        # "What's the difference between the bagel mix and pretzel mix?",
        # "Recommend a gluten-free product for making cookies",
        # "Which gingerbread mix is best for a beginner?"
    ]
    
    logger.info("\n" + "=" * 60)
    logger.info("Testing LangGraph Agent:")
    logger.info("=" * 60)
    
    for i, query in enumerate(test_queries, 1):
        logger.info(f"\n{'='*60}")
        logger.info(f"Query {i}: {query}")
        logger.info("="*60)
        
        result = agent.query(query)
        
        logger.info(f"\nAnswer:")
        logger.info(result['answer'])
        
        if result.get('reasoning_steps'):
            logger.info(f"\nReasoning Steps ({len(result['reasoning_steps'])}):")
            for j, step in enumerate(result['reasoning_steps'], 1):
                logger.info(f"  {j}. {step}")
        
        if result.get('sources'):
            logger.info(f"\nSources ({len(result['sources'])} products):")
            for j, source in enumerate(result['sources'][:3], 1):  # Show top 3
                logger.info(f"  {j}. {source.get('name', 'Unknown')} (SKU: {source.get('sku', 'N/A')})")
        
        if result.get('error'):
            logger.warning(f"\nError: {result['error']}")
    
    # Try to visualize graph
    logger.info("\n" + "=" * 60)
    logger.info("Graph Structure:")
    logger.info("=" * 60)
    try:
        graph = agent.get_graph()
        logger.info(f"Nodes: {list(graph.nodes.keys())}")
        logger.info(f"Edges: {len(list(graph.edges))} edges")
        logger.info("\nGraph visualization attempted (check agent_graph.png if available)")
        agent.visualize_graph()
    except Exception as e:
        logger.warning(f"Could not get graph details: {e}")
    
    logger.info("\n" + "=" * 60)
    logger.info("✓ Agent test complete!")
    logger.info("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

