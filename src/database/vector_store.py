"""
Vector database manager using ChromaDB for embeddings
"""

import chromadb
from chromadb.config import Settings
from pathlib import Path
from typing import List, Dict, Any, Optional
from loguru import logger


class VectorStoreManager:
    """Manages ChromaDB vector store for product embeddings"""
    
    def __init__(self, persist_directory: str, collection_name: str = "products"):
        """
        Initialize vector store manager
        
        Args:
            persist_directory: Directory to persist ChromaDB data
            collection_name: Name of the collection to store embeddings
        """
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory),
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Product embeddings for King Arthur Baking mixes"}
        )
        
        logger.info(f"Vector store initialized at: {self.persist_directory}")
        logger.info(f"Collection '{collection_name}' ready (count: {self.collection.count()})")
    
    def add_embeddings(
        self,
        ids: List[str],
        embeddings: List[List[float]],
        metadatas: List[Dict[str, Any]],
        documents: Optional[List[str]] = None
    ):
        """
        Add embeddings to the vector store
        
        Args:
            ids: List of unique IDs for each embedding
            embeddings: List of embedding vectors
            metadatas: List of metadata dictionaries for each embedding
            documents: Optional list of document texts
        """
        try:
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                metadatas=metadatas,
                documents=documents
            )
            logger.info(f"Added {len(ids)} embeddings to vector store")
        except Exception as e:
            logger.error(f"Error adding embeddings: {e}")
            raise
    
    def update_embeddings(
        self,
        ids: List[str],
        embeddings: Optional[List[List[float]]] = None,
        metadatas: Optional[List[Dict[str, Any]]] = None,
        documents: Optional[List[str]] = None
    ):
        """
        Update existing embeddings
        
        Args:
            ids: List of IDs to update
            embeddings: Optional new embeddings
            metadatas: Optional new metadata
            documents: Optional new documents
        """
        try:
            self.collection.update(
                ids=ids,
                embeddings=embeddings,
                metadatas=metadatas,
                documents=documents
            )
            logger.info(f"Updated {len(ids)} embeddings in vector store")
        except Exception as e:
            logger.error(f"Error updating embeddings: {e}")
            raise
    
    def query(
        self,
        query_embeddings: List[List[float]],
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None,
        where_document: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query the vector store
        
        Args:
            query_embeddings: List of query embedding vectors
            n_results: Number of results to return
            where: Optional metadata filter
            where_document: Optional document filter
            
        Returns:
            Dictionary with ids, distances, metadatas, and documents
        """
        try:
            results = self.collection.query(
                query_embeddings=query_embeddings,
                n_results=n_results,
                where=where,
                where_document=where_document
            )
            logger.debug(f"Query returned {len(results.get('ids', [{}])[0])} results")
            return results
        except Exception as e:
            logger.error(f"Error querying vector store: {e}")
            raise
    
    def get_by_ids(self, ids: List[str]) -> Dict[str, Any]:
        """
        Get embeddings by IDs
        
        Args:
            ids: List of IDs to retrieve
            
        Returns:
            Dictionary with ids, embeddings, metadatas, and documents
        """
        try:
            results = self.collection.get(ids=ids)
            return results
        except Exception as e:
            logger.error(f"Error getting embeddings by IDs: {e}")
            raise
    
    def delete(self, ids: Optional[List[str]] = None, where: Optional[Dict[str, Any]] = None):
        """
        Delete embeddings from the vector store
        
        Args:
            ids: Optional list of IDs to delete
            where: Optional metadata filter for deletion
        """
        try:
            self.collection.delete(ids=ids, where=where)
            logger.info(f"Deleted embeddings from vector store")
        except Exception as e:
            logger.error(f"Error deleting embeddings: {e}")
            raise
    
    def get_count(self) -> int:
        """Get total number of embeddings in the collection"""
        return self.collection.count()
    
    def reset_collection(self):
        """Reset the collection (delete all data)"""
        try:
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "Product embeddings for King Arthur Baking mixes"}
            )
            logger.warning(f"Collection '{self.collection_name}' has been reset")
        except Exception as e:
            logger.error(f"Error resetting collection: {e}")
            raise

