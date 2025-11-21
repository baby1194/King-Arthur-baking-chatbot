"""
OpenAI embedding generation for products
"""

from typing import List, Dict, Any
from openai import OpenAI
from loguru import logger
from config.settings import settings


class EmbeddingGenerator:
    """Generate embeddings using OpenAI API"""
    
    def __init__(self):
        """Initialize OpenAI client"""
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set in environment or .env file")
        
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_EMBEDDING_MODEL
        logger.info(f"Embedding generator initialized with model: {self.model}")
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise
    
    def generate_embeddings_batch(self, texts: List[str], batch_size: int = 100) -> List[List[float]]:
        """
        Generate embeddings for multiple texts in batches
        
        Args:
            texts: List of texts to embed
            batch_size: Number of texts to process per batch
            
        Returns:
            List of embedding vectors
        """
        all_embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            logger.info(f"Generating embeddings for batch {i//batch_size + 1} ({len(batch)} texts)...")
            
            try:
                response = self.client.embeddings.create(
                    model=self.model,
                    input=batch
                )
                batch_embeddings = [item.embedding for item in response.data]
                all_embeddings.extend(batch_embeddings)
            except Exception as e:
                logger.error(f"Error generating embeddings for batch: {e}")
                raise
        
        logger.info(f"Generated {len(all_embeddings)} embeddings")
        return all_embeddings
    
    def create_product_text(self, product: Dict[str, Any]) -> str:
        """
        Create searchable text from product data
        
        Args:
            product: Product dictionary
            
        Returns:
            Combined text for embedding
        """
        parts = []
        
        # Add product name
        if product.get('name'):
            parts.append(f"Product: {product['name']}")
        
        # Add description title
        if product.get('description_title'):
            parts.append(product['description_title'])
        
        # Add description content
        if product.get('description_content'):
            parts.append(product['description_content'])
        
        # Add ingredients
        if product.get('ingredients'):
            parts.append(f"Ingredients: {product['ingredients']}")
        
        # Add SKU for reference
        if product.get('sku'):
            parts.append(f"SKU: {product['sku']}")
        
        # print("parts: ", "\n".join(parts))
        return "\n".join(parts)

