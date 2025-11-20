import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from loguru import logger


class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        self._ensure_db_directory()
    
    def _ensure_db_directory(self):
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
    
    def connect(self):
        if self.conn is None:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row
            logger.info(f"Connected to database: {self.db_path}")
    
    def disconnect(self):
        if self.conn:
            self.conn.close()
            self.conn = None
            logger.info("Disconnected from database")
    
    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
    
    def create_tables(self):
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        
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
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_products_sku ON products(sku)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_products_name ON products(name)
        """)
        
        self.conn.commit()
        logger.info("Database tables created successfully")
    
    def insert_product(self, product: Dict[str, Any], scraped_at: Optional[str] = None) -> int:
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        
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
        
        if product_id == 0:
            cursor.execute("SELECT id FROM products WHERE sku = ?", (product.get('sku'),))
            row = cursor.fetchone()
            product_id = row[0] if row else None
        
        logger.debug(f"Inserted/updated product: {product.get('name')} (ID: {product_id})")
        return product_id
    
    def insert_products_batch(self, products: List[Dict[str, Any]], scraped_at: Optional[str] = None):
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
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM products WHERE sku = ?", (sku,))
        row = cursor.fetchone()
        
        if row:
            return dict(row)
        return None
    
    def get_all_products(self) -> List[Dict[str, Any]]:
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM products ORDER BY name")
        rows = cursor.fetchall()
        
        return [dict(row) for row in rows]
    
    def get_product_count(self) -> int:
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM products")
        count = cursor.fetchone()[0]
        return count
    
    def search_products(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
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
        if self.conn is None:
            self.connect()
        
        cursor = self.conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS products")
        self.conn.commit()
        logger.warning("All tables dropped")

