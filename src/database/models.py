"""
Database models and schema definitions
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from loguru import logger


class DatabaseManager:
    """Manages SQLite database operations for products"""
    
    def __init__(self, db_path: str):
        """
        Initialize database manager
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        self._ensure_db_directory()
    
    def _ensure_db_directory(self):
        """Ensure database directory exists"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
    
    def connect(self):
        """Connect to database"""
        if self.conn is None:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row  # Enable column access by name
            logger.info(f"Connected to database: {self.db_path}")
    
    def disconnect(self):
        """Disconnect from database"""
        if self.conn:
            self.conn.close()
            self.conn = None
            logger.info("Disconnected from database")
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()
    
    def create_tables(self):
        """Create database tables"""
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        
        # Products table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                sku TEXT UNIQUE NOT NULL,
                price TEXT,
                link TEXT NOT NULL,
                description_title TEXT,
                description_content TEXT,
                ingredients TEXT,
                html_file_path TEXT,
                scraped_at TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes for better query performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_products_sku ON products(sku)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_products_name ON products(name)
        """)
        
        self.conn.commit()
        logger.info("Database tables created successfully")
    
    def insert_product(self, product: Dict[str, Any], scraped_at: Optional[str] = None) -> int:
        """
        Insert a product into the database
        
        Args:
            product: Product dictionary with fields: name, sku, price, link, 
                    description_title, description_content, ingredients, html_file_path
            scraped_at: Timestamp when product was scraped
            
        Returns:
            Product ID
        """
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        
        # Use ON CONFLICT to update existing products (based on SKU)
        cursor.execute("""
            INSERT INTO products (
                name, sku, price, link, description_title, 
                description_content, ingredients, html_file_path, scraped_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(sku) DO UPDATE SET
                name = excluded.name,
                price = excluded.price,
                link = excluded.link,
                description_title = excluded.description_title,
                description_content = excluded.description_content,
                ingredients = excluded.ingredients,
                html_file_path = excluded.html_file_path,
                scraped_at = excluded.scraped_at,
                updated_at = CURRENT_TIMESTAMP
        """, (
            product.get('name'),
            product.get('sku'),
            product.get('price'),
            product.get('link'),
            product.get('description_title'),
            product.get('description_content'),
            product.get('ingredients'),
            product.get('html_file_path'),
            scraped_at or datetime.now().isoformat(),
            datetime.now().isoformat()
        ))
        
        self.conn.commit()
        product_id = cursor.lastrowid
        
        # If product already existed, get its ID
        if product_id == 0:
            cursor.execute("SELECT id FROM products WHERE sku = ?", (product.get('sku'),))
            row = cursor.fetchone()
            product_id = row[0] if row else None
        
        logger.debug(f"Inserted/updated product: {product.get('name')} (ID: {product_id})")
        return product_id
    
    def insert_products_batch(self, products: List[Dict[str, Any]], scraped_at: Optional[str] = None):
        """
        Insert multiple products in a batch
        
        Args:
            products: List of product dictionaries
            scraped_at: Timestamp when products were scraped
        """
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        scraped_at_value = scraped_at or datetime.now().isoformat()
        
        for product in products:
            cursor.execute("""
                INSERT INTO products (
                    name, sku, price, link, description_title, 
                    description_content, ingredients, html_file_path, scraped_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(sku) DO UPDATE SET
                    name = excluded.name,
                    price = excluded.price,
                    link = excluded.link,
                    description_title = excluded.description_title,
                    description_content = excluded.description_content,
                    ingredients = excluded.ingredients,
                    html_file_path = excluded.html_file_path,
                    scraped_at = excluded.scraped_at,
                    updated_at = CURRENT_TIMESTAMP
            """, (
                product.get('name'),
                product.get('sku'),
                product.get('price'),
                product.get('link'),
                product.get('description_title'),
                product.get('description_content'),
                product.get('ingredients'),
                product.get('html_file_path'),
                scraped_at_value,
                datetime.now().isoformat()
            ))
        
        self.conn.commit()
        logger.info(f"Inserted/updated {len(products)} products")
    
    def get_product_by_sku(self, sku: str) -> Optional[Dict[str, Any]]:
        """Get product by SKU"""
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM products WHERE sku = ?", (sku,))
        row = cursor.fetchone()
        
        if row:
            return dict(row)
        return None
    
    def get_all_products(self) -> List[Dict[str, Any]]:
        """Get all products"""
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM products ORDER BY name")
        rows = cursor.fetchall()
        
        return [dict(row) for row in rows]
    
    def get_product_count(self) -> int:
        """Get total number of products"""
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM products")
        count = cursor.fetchone()[0]
        return count
    
    def search_products(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search products by name or description
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching products
        """
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        search_pattern = f"%{query}%"
        
        cursor.execute("""
            SELECT * FROM products 
            WHERE name LIKE ? 
               OR description_content LIKE ?
               OR ingredients LIKE ?
            ORDER BY name
            LIMIT ?
        """, (search_pattern, search_pattern, search_pattern, limit))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def drop_tables(self):
        """Drop all tables (use with caution!)"""
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS products")
        self.conn.commit()
        logger.warning("All tables dropped")

