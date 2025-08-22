"""Excel data exporter."""

from typing import List, Dict, Any, Optional
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows

from .base import BaseExporter
from ..ai.models import ProductData


class ExcelExporter(BaseExporter):
    """Excel file exporter for product data."""
    
    async def export(
        self,
        products: List[ProductData],
        filename: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Export products to Excel file.
        
        Args:
            products: List of product data to export
            filename: Optional filename (will generate if not provided)
            **kwargs: Additional Excel options (sheet_name, styling, etc.)
            
        Returns:
            Path to exported Excel file
        """
        if not products:
            raise ValueError("No products to export")
        
        # Generate filename if not provided
        if not filename:
            filename = self._generate_filename("xlsx")
        else:
            filename = self._sanitize_filename(filename)
            if not filename.endswith('.xlsx'):
                filename += '.xlsx'
        
        filepath = self.output_dir / filename
        
        # Excel options
        sheet_name = kwargs.get('sheet_name', 'Products')
        apply_styling = kwargs.get('styling', True)
        
        # Convert products to DataFrame
        df = self._products_to_dataframe(products)
        
        # Create Excel workbook
        wb = Workbook()
        ws = wb.active
        ws.title = sheet_name
        
        # Write data to worksheet
        for r in dataframe_to_rows(df, index=False, header=True):
            ws.append(r)
        
        # Apply styling if requested
        if apply_styling:
            self._apply_styling(ws)
        
        # Save workbook
        wb.save(filepath)
        
        return str(filepath)
    
    def _products_to_dataframe(self, products: List[ProductData]) -> pd.DataFrame:
        """Convert products to pandas DataFrame."""
        data = []
        
        for product in products:
            row = {
                'Name': product.name,
                'Description': product.description,
                'Brand': product.brand,
                'Model': product.model,
                'SKU': product.sku,
                'Price Amount': product.price.amount if product.price else None,
                'Price Currency': product.price.currency if product.price else None,
                'Price Text': product.price.original_text if product.price else None,
                'Category': product.category,
                'Subcategory': product.subcategory,
                'Availability': product.availability,
                'Stock Quantity': product.stock_quantity,
                'Source URL': str(product.source_url),
                'Extraction Time': product.extraction_timestamp,
                'Confidence Score': product.confidence_score,
                'Features': '; '.join(product.features),
                'Tags': '; '.join(product.tags),
                'Images': '; '.join(str(img) for img in product.images),
                'Videos': '; '.join(str(vid) for vid in product.videos),
            }
            
            # Add specifications as separate columns
            for spec in product.specifications:
                row[f"Spec: {spec.name}"] = spec.value
            
            data.append(row)
        
        return pd.DataFrame(data)
    
    def _apply_styling(self, worksheet):
        """Apply styling to Excel worksheet."""
        # Header styling
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        
        # Apply header styling
        for cell in worksheet[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
        
        # Auto-adjust column widths
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            
            # Set column width with some padding
            adjusted_width = min(max_length + 2, 50)  # Cap at 50 characters
            worksheet.column_dimensions[column_letter].width = adjusted_width
        
        # Freeze header row
        worksheet.freeze_panes = "A2"
