"""
Database module for storing product data and embeddings
"""

from .models import DatabaseManager
from .vector_store import VectorStoreManager

__all__ = ["DatabaseManager", "VectorStoreManager"]
