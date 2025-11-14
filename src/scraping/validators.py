"""
Data validation utilities for scraped products
"""

from typing import Dict, List, Optional
from loguru import logger


class ProductValidator:
    """Validator for product data"""
    
    REQUIRED_FIELDS = ['url', 'name']
    OPTIONAL_FIELDS = ['description', 'price', 'sku', 'images', 'category', 'availability']
    
    @staticmethod
    def validate_product(product: Dict) -> tuple[bool, List[str]]:
        """
        Validate a single product
        
        Args:
            product: Product dictionary
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check required fields
        for field in ProductValidator.REQUIRED_FIELDS:
            if not product.get(field):
                errors.append(f"Missing required field: {field}")
        
        # Validate URL format
        if product.get('url'):
            if not product['url'].startswith(('http://', 'https://')):
                errors.append(f"Invalid URL format: {product['url']}")
        
        # Validate price format if present
        if product.get('price'):
            price = str(product['price'])
            # Remove common currency symbols and check if numeric
            price_clean = price.replace('$', '').replace(',', '').strip()
            try:
                float(price_clean)
            except ValueError:
                errors.append(f"Invalid price format: {product['price']}")
        
        # Validate images are URLs
        if product.get('images'):
            if not isinstance(product['images'], list):
                errors.append("Images must be a list")
            else:
                for img_url in product['images']:
                    if not img_url.startswith(('http://', 'https://')):
                        errors.append(f"Invalid image URL: {img_url}")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_products(products: List[Dict]) -> Dict[str, any]:
        """
        Validate a list of products
        
        Args:
            products: List of product dictionaries
            
        Returns:
            Dictionary with validation results
        """
        results = {
            'total': len(products),
            'valid': 0,
            'invalid': 0,
            'errors': [],
        }
        
        for i, product in enumerate(products):
            is_valid, errors = ProductValidator.validate_product(product)
            if is_valid:
                results['valid'] += 1
            else:
                results['invalid'] += 1
                results['errors'].append({
                    'index': i,
                    'product': product.get('name', 'Unknown'),
                    'url': product.get('url', 'Unknown'),
                    'errors': errors,
                })
        
        return results
    
    @staticmethod
    def clean_product(product: Dict) -> Dict:
        """
        Clean and normalize product data
        
        Args:
            product: Product dictionary
            
        Returns:
            Cleaned product dictionary
        """
        cleaned = product.copy()
        
        # Strip whitespace from string fields
        string_fields = ['name', 'description', 'price', 'sku', 'availability', 'ingredients', 'nutrition_info']
        for field in string_fields:
            if field in cleaned and isinstance(cleaned[field], str):
                cleaned[field] = cleaned[field].strip()
        
        # Ensure images is a list
        if 'images' in cleaned:
            if not isinstance(cleaned['images'], list):
                cleaned['images'] = []
            # Remove empty image URLs
            cleaned['images'] = [img for img in cleaned['images'] if img]
        
        # Ensure category has a default
        if not cleaned.get('category'):
            cleaned['category'] = 'Mixes'
        
        # Remove empty fields (optional)
        cleaned = {k: v for k, v in cleaned.items() if v}
        
        return cleaned




