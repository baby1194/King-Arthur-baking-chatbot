"""
RAG (Retrieval Augmented Generation) implementation using LangChain
"""

from typing import List, Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from loguru import logger
from config.settings import settings
from src.database import VectorStoreManager, DatabaseManager, EmbeddingGenerator


class RAGSystem:
    """RAG system for product queries"""
    
    def __init__(self):
        """Initialize RAG system with LangChain and vector store"""
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set in environment or .env file")
        
        # Initialize LLM
        self.llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            temperature=0.7,
            api_key=settings.OPENAI_API_KEY
        )
        
        # Initialize vector store and embedding generator
        self.vector_store = VectorStoreManager(
            persist_directory=settings.VECTOR_DB_PATH,
            collection_name="products"
        )
        
        self.embedding_gen = EmbeddingGenerator()
        
        # Create prompt template
        from src.agent.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
        
        system_message = SystemMessagePromptTemplate.from_template(SYSTEM_PROMPT)
        human_message = HumanMessagePromptTemplate.from_template(USER_PROMPT_TEMPLATE)
        
        self.prompt = ChatPromptTemplate.from_messages([
            system_message,
            human_message
        ])
        
        # Initialize database manager for getting full product details
        self.db_manager = DatabaseManager(settings.DATABASE_PATH)
        
        logger.info("RAG system initialized")
    
    def retrieve_context(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve relevant product context for a query
        
        Args:
            query: User query
            k: Number of results to retrieve
            
        Returns:
            List of product dictionaries with context
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_gen.generate_embedding(query)
            
            # Query vector store
            results = self.vector_store.query(
                query_embeddings=[query_embedding],
                n_results=k
            )
            
            # Get full product details from database
            products = []
            self.db_manager.connect()
            
            if results.get('ids') and len(results['ids'][0]) > 0:
                for i, product_id in enumerate(results['ids'][0]):
                    metadata = results['metadatas'][0][i] if results.get('metadatas') else {}
                    document = results['documents'][0][i] if results.get('documents') else ''
                    
                    # Get full product from database
                    try:
                        product = self.db_manager.get_product_by_sku(metadata.get('sku', ''))
                        if not product:
                            # Try to get by ID
                            db_product_id = metadata.get('product_id')
                            if db_product_id:
                                all_products = self.db_manager.get_all_products()
                                product = next((p for p in all_products if str(p.get('id')) == str(db_product_id)), None)
                        
                        if product:
                            products.append({
                                'product': product,
                                'document': document,
                                'metadata': metadata
                            })
                    except Exception as e:
                        logger.warning(f"Error retrieving product: {e}")
                        # Still include the document even if we can't get full product
                        products.append({
                            'product': None,
                            'document': document,
                            'metadata': metadata
                        })
            
            self.db_manager.disconnect()
            
            logger.debug(f"Retrieved {len(products)} products for query: {query}")
            return products
            
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            return []
    
    def format_context(self, products: List[Dict[str, Any]]) -> str:
        """
        Format retrieved products into context string
        
        Args:
            products: List of product dictionaries
            
        Returns:
            Formatted context string
        """
        if not products:
            return "No relevant products found in the database."
        
        context_parts = []
        for i, item in enumerate(products, 1):
            product = item.get('product')
            doc = item.get('document', '')
            
            if product:
                context_parts.append(f"Product {i}:")
                context_parts.append(f"  Name: {product.get('name', 'Unknown')}")
                context_parts.append(f"  SKU: {product.get('sku', 'N/A')}")
                context_parts.append(f"  Price: {product.get('price', 'N/A')}")
                if product.get('description_title'):
                    context_parts.append(f"  Description: {product.get('description_title')}")
                if product.get('description_content'):
                    context_parts.append(f"  {product.get('description_content')}")
                if product.get('ingredients'):
                    context_parts.append(f"  Ingredients: {product.get('ingredients')}")
            else:
                # Fallback to document content
                context_parts.append(f"Product {i}:")
                context_parts.append(f"  {doc}")
            
            context_parts.append("")  # Empty line between products
        
        return "\n".join(context_parts)
    
    def generate_answer_from_context(self, question: str, context: str, products: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate answer from existing context (without retrieving again)
        
        Args:
            question: User question
            context: Already formatted context string
            products: Already retrieved products list
            
        Returns:
            Dictionary with answer and sources
        """
        try:
            # Generate answer using LLM with provided context
            messages = self.prompt.format_messages(
                context=context,
                question=question
            )
            
            response = self.llm.invoke(messages)
            answer = response.content
            
            # Extract source product information from provided products
            sources = []
            for item in products:
                product = item.get('product')
                if product:
                    sources.append({
                        'name': product.get('name', ''),
                        'sku': product.get('sku', ''),
                        'price': product.get('price', ''),
                        'link': product.get('link', '')
                    })
            
            return {
                'answer': answer,
                'sources': sources,
                'context_products': len(products)
            }
            
        except Exception as e:
            logger.error(f"Error generating answer from context: {e}")
            return {
                'answer': f"I apologize, but I encountered an error while processing your question: {str(e)}",
                'sources': [],
                'context_products': 0,
                'error': str(e)
            }
    
    def query(self, question: str) -> Dict[str, Any]:
        """
        Answer a question using RAG (retrieves and generates)
        
        Args:
            question: User question
            
        Returns:
            Dictionary with answer, sources, and metadata
        """
        try:
            # Retrieve relevant context
            products = self.retrieve_context(question)
            context = self.format_context(products)
            
            # Generate answer using existing context
            return self.generate_answer_from_context(question, context, products)
            
        except Exception as e:
            logger.error(f"Error in RAG query: {e}")
            return {
                'answer': f"I apologize, but I encountered an error while processing your question: {str(e)}",
                'sources': [],
                'context_products': 0,
                'query': question,
                'error': str(e)
            }

