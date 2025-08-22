"""CSV data exporter."""

import csv
from typing import List, Dict, Any, Optional
from pathlib import Path

from .base import BaseExporter
from ..ai.models import ProductData


class CSVExporter(BaseExporter):
    """CSV file exporter for product data."""
    
    async def export(
        self,
        products: List[ProductData],
        filename: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Export products to CSV file.
        
        Args:
            products: List of product data to export
            filename: Optional filename (will generate if not provided)
            **kwargs: Additional CSV options (delimiter, encoding, etc.)
            
        Returns:
            Path to exported CSV file
        """
        if not products:
            raise ValueError("No products to export")
        
        # Generate filename if not provided
        if not filename:
            filename = self._generate_filename("csv")
        else:
            filename = self._sanitize_filename(filename)
            if not filename.endswith('.csv'):
                filename += '.csv'
        
        filepath = self.output_dir / filename
        
        # CSV options
        delimiter = kwargs.get('delimiter', ',')
        encoding = kwargs.get('encoding', 'utf-8')
        
        # Prepare data for CSV
        fieldnames = self._get_fieldnames(products)
        rows = [self._product_to_dict(product) for product in products]
        
        # Write CSV file
        with open(filepath, 'w', newline='', encoding=encoding) as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=delimiter)
            writer.writeheader()
            writer.writerows(rows)
        
        return str(filepath)
    
    def _get_fieldnames(self, products: List[ProductData]) -> List[str]:
        """Get all unique field names from products."""
        fieldnames = [
            'name', 'description', 'brand', 'model', 'sku',
            'price_amount', 'price_currency', 'price_original_text',
            'category', 'subcategory', 'availability', 'stock_quantity',
            'source_url', 'extraction_timestamp', 'confidence_score'
        ]
        
        # Add specification fields
        spec_names = set()
        for product in products:
            for spec in product.specifications:
                spec_names.add(f"spec_{spec.name}")
        
        fieldnames.extend(sorted(spec_names))
        
        # Add feature and tag fields
        fieldnames.extend(['features', 'tags', 'images', 'videos'])
        
        return fieldnames
    
    def _product_to_dict(self, product: ProductData) -> Dict[str, Any]:
        """Convert ProductData to dictionary for CSV export."""
        data = {
            'name': product.name,
            'description': product.description,
            'brand': product.brand,
            'model': product.model,
            'sku': product.sku,
            'price_amount': product.price.amount if product.price else None,
            'price_currency': product.price.currency if product.price else None,
            'price_original_text': product.price.original_text if product.price else None,
            'category': product.category,
            'subcategory': product.subcategory,
            'availability': product.availability,
            'stock_quantity': product.stock_quantity,
            'source_url': str(product.source_url),
            'extraction_timestamp': product.extraction_timestamp.isoformat(),
            'confidence_score': product.confidence_score,
            'features': '; '.join(product.features),
            'tags': '; '.join(product.tags),
            'images': '; '.join(str(img) for img in product.images),
            'videos': '; '.join(str(vid) for vid in product.videos),
        }
        
        # Add specifications
        for spec in product.specifications:
            data[f"spec_{spec.name}"] = spec.value
        
        return data
