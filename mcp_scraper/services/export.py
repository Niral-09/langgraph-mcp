"""Data export service for CSV and Excel formats."""

import csv
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows

from ..ai.models import ProductData, ScrapingJob
from ..utils.config import config
from ..monitoring.logger import Logger


class ExportService:
    """Service for exporting scraped data to various formats."""
    
    def __init__(self):
        self.logger = Logger()
        self.export_dir = Path(config.export_dir)
        self.export_dir.mkdir(parents=True, exist_ok=True)
        
        # Standard column mapping for exports
        self.column_mapping = {
            'name': 'Product Name',
            'description': 'Description',
            'brand': 'Brand',
            'model': 'Model',
            'sku': 'SKU/Article Number',
            'price_amount': 'Price',
            'price_currency': 'Currency',
            'category': 'Category',
            'availability': 'Availability',
            'source_url': 'Source URL',
            'confidence_score': 'Confidence Score',
            'scraped_at': 'Scraped At'
        }
    
    async def export_job_data(self, job: ScrapingJob, format: str = 'csv') -> str:
        """Export job data to specified format."""
        try:
            if not job.products:
                raise ValueError("No products to export")
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_url = self._sanitize_filename(str(job.url))
            filename = f"scrape_{safe_url}_{timestamp}.{format.lower()}"
            filepath = self.export_dir / filename
            
            # Export based on format
            if format.lower() == 'csv':
                await self._export_csv(job.products, filepath)
            elif format.lower() in ['xlsx', 'excel']:
                await self._export_excel(job.products, filepath, job)
            elif format.lower() == 'json':
                await self._export_json(job.products, filepath, job)
            else:
                raise ValueError(f"Unsupported export format: {format}")
            
            # Update job with export info
            job.export_files.append({
                'format': format.lower(),
                'filename': filename,
                'filepath': str(filepath),
                'created_at': datetime.now(),
                'size_bytes': filepath.stat().st_size if filepath.exists() else 0
            })
            
            self.logger.log_export(
                job.job_id,
                format.lower(),
                filename,
                len(job.products)
            )
            
            return str(filepath)
            
        except Exception as e:
            self.logger.error("Export failed", 
                            job_id=job.job_id, 
                            format=format, 
                            error=str(e))
            raise
    
    async def _export_csv(self, products: List[ProductData], filepath: Path):
        """Export products to CSV format."""
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write header
                headers = list(self.column_mapping.values())
                
                # Add specification columns
                all_spec_names = set()
                for product in products:
                    for spec in product.specifications:
                        all_spec_names.add(spec.name)
                
                spec_headers = sorted(all_spec_names)
                headers.extend(spec_headers)
                headers.extend(['Images', 'Features'])
                
                writer.writerow(headers)
                
                # Write product data
                for product in products:
                    row = self._product_to_row(product, spec_headers)
                    writer.writerow(row)
            
            self.logger.info("CSV export completed", filepath=str(filepath))
            
        except Exception as e:
            self.logger.error("CSV export failed", filepath=str(filepath), error=str(e))
            raise
    
    async def _export_excel(self, products: List[ProductData], filepath: Path, job: ScrapingJob):
        """Export products to Excel format with formatting."""
        try:
            # Create workbook
            wb = Workbook()
            
            # Create products sheet
            ws_products = wb.active
            ws_products.title = "Products"
            
            # Prepare data for DataFrame
            data = []
            all_spec_names = set()
            
            # Collect all specification names
            for product in products:
                for spec in product.specifications:
                    all_spec_names.add(spec.name)
            
            spec_headers = sorted(all_spec_names)
            
            # Convert products to rows
            for product in products:
                row_data = self._product_to_dict(product, spec_headers)
                data.append(row_data)
            
            # Create DataFrame
            df = pd.DataFrame(data)
            
            # Write DataFrame to Excel
            for r in dataframe_to_rows(df, index=False, header=True):
                ws_products.append(r)
            
            # Format the Excel sheet
            self._format_excel_sheet(ws_products, len(data))
            
            # Create summary sheet
            ws_summary = wb.create_sheet("Summary")
            self._create_summary_sheet(ws_summary, job, products)
            
            # Save workbook
            wb.save(filepath)
            
            self.logger.info("Excel export completed", filepath=str(filepath))
            
        except Exception as e:
            self.logger.error("Excel export failed", filepath=str(filepath), error=str(e))
            raise
    
    async def _export_json(self, products: List[ProductData], filepath: Path, job: ScrapingJob):
        """Export products to JSON format."""
        try:
            export_data = {
                'job_info': {
                    'job_id': job.job_id,
                    'url': str(job.url),
                    'scraped_at': job.created_at.isoformat() if job.created_at else None,
                    'total_products': len(products)
                },
                'products': [product.dict() for product in products]
            }
            
            with open(filepath, 'w', encoding='utf-8') as jsonfile:
                json.dump(export_data, jsonfile, indent=2, default=str, ensure_ascii=False)
            
            self.logger.info("JSON export completed", filepath=str(filepath))
            
        except Exception as e:
            self.logger.error("JSON export failed", filepath=str(filepath), error=str(e))
            raise
    
    def _product_to_row(self, product: ProductData, spec_headers: List[str]) -> List[str]:
        """Convert product to CSV row."""
        row = [
            product.name or '',
            product.description or '',
            product.brand or '',
            product.model or '',
            product.sku or '',
            product.price.amount if product.price else '',
            product.price.currency.value if product.price else '',
            product.category.value if product.category else '',
            product.availability.value if product.availability else '',
            product.source_url or '',
            product.confidence_score or '',
            datetime.now().isoformat()
        ]
        
        # Add specifications
        spec_dict = {spec.name: spec.value for spec in product.specifications}
        for spec_name in spec_headers:
            row.append(spec_dict.get(spec_name, ''))
        
        # Add images and features
        row.append('; '.join(product.images) if product.images else '')
        row.append('; '.join(product.features) if product.features else '')
        
        return row
    
    def _product_to_dict(self, product: ProductData, spec_headers: List[str]) -> Dict[str, Any]:
        """Convert product to dictionary for DataFrame."""
        data = {
            'Product Name': product.name or '',
            'Description': product.description or '',
            'Brand': product.brand or '',
            'Model': product.model or '',
            'SKU/Article Number': product.sku or '',
            'Price': product.price.amount if product.price else '',
            'Currency': product.price.currency.value if product.price else '',
            'Category': product.category.value if product.category else '',
            'Availability': product.availability.value if product.availability else '',
            'Source URL': product.source_url or '',
            'Confidence Score': product.confidence_score or '',
            'Scraped At': datetime.now().isoformat()
        }
        
        # Add specifications
        spec_dict = {spec.name: spec.value for spec in product.specifications}
        for spec_name in spec_headers:
            data[spec_name] = spec_dict.get(spec_name, '')
        
        # Add images and features
        data['Images'] = '; '.join(product.images) if product.images else ''
        data['Features'] = '; '.join(product.features) if product.features else ''
        
        return data
    
    def _format_excel_sheet(self, worksheet, num_rows: int):
        """Apply formatting to Excel worksheet."""
        # Header formatting
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        
        # Apply header formatting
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
            
            adjusted_width = min(max_length + 2, 50)  # Max width of 50
            worksheet.column_dimensions[column_letter].width = adjusted_width
        
        # Freeze header row
        worksheet.freeze_panes = "A2"
    
    def _create_summary_sheet(self, worksheet, job: ScrapingJob, products: List[ProductData]):
        """Create summary sheet with job statistics."""
        # Job information
        worksheet['A1'] = "Scraping Job Summary"
        worksheet['A1'].font = Font(bold=True, size=16)
        
        worksheet['A3'] = "Job ID:"
        worksheet['B3'] = job.job_id
        
        worksheet['A4'] = "Source URL:"
        worksheet['B4'] = str(job.url)
        
        worksheet['A5'] = "Scraped At:"
        worksheet['B5'] = job.created_at.isoformat() if job.created_at else ''
        
        worksheet['A6'] = "Total Products:"
        worksheet['B6'] = len(products)
        
        # Product statistics
        worksheet['A8'] = "Product Statistics"
        worksheet['A8'].font = Font(bold=True, size=14)
        
        # Count by category
        category_counts = {}
        brand_counts = {}
        price_range = {'min': float('inf'), 'max': 0}
        
        for product in products:
            # Category counts
            category = product.category.value if product.category else 'Unknown'
            category_counts[category] = category_counts.get(category, 0) + 1
            
            # Brand counts
            brand = product.brand or 'Unknown'
            brand_counts[brand] = brand_counts.get(brand, 0) + 1
            
            # Price range
            if product.price and product.price.amount:
                price_range['min'] = min(price_range['min'], product.price.amount)
                price_range['max'] = max(price_range['max'], product.price.amount)
        
        # Write category statistics
        row = 10
        worksheet[f'A{row}'] = "Categories:"
        worksheet[f'A{row}'].font = Font(bold=True)
        row += 1
        
        for category, count in sorted(category_counts.items()):
            worksheet[f'A{row}'] = category
            worksheet[f'B{row}'] = count
            row += 1
        
        # Write brand statistics (top 10)
        row += 1
        worksheet[f'A{row}'] = "Top Brands:"
        worksheet[f'A{row}'].font = Font(bold=True)
        row += 1
        
        top_brands = sorted(brand_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        for brand, count in top_brands:
            worksheet[f'A{row}'] = brand
            worksheet[f'B{row}'] = count
            row += 1
        
        # Price range
        if price_range['min'] != float('inf'):
            row += 1
            worksheet[f'A{row}'] = "Price Range:"
            worksheet[f'A{row}'].font = Font(bold=True)
            row += 1
            worksheet[f'A{row}'] = "Minimum:"
            worksheet[f'B{row}'] = f"€{price_range['min']:.2f}"
            row += 1
            worksheet[f'A{row}'] = "Maximum:"
            worksheet[f'B{row}'] = f"€{price_range['max']:.2f}"
    
    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename for safe file system usage."""
        # Remove or replace invalid characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        
        # Remove protocol and www
        filename = re.sub(r'^https?://', '', filename)
        filename = re.sub(r'^www\.', '', filename)
        
        # Limit length
        if len(filename) > 50:
            filename = filename[:50]
        
        return filename
    
    async def list_export_files(self) -> List[Dict[str, Any]]:
        """List all export files in the export directory."""
        try:
            files = []
            
            for file_path in self.export_dir.glob('*'):
                if file_path.is_file():
                    stat = file_path.stat()
                    files.append({
                        'filename': file_path.name,
                        'filepath': str(file_path),
                        'size_bytes': stat.st_size,
                        'created_at': datetime.fromtimestamp(stat.st_ctime),
                        'modified_at': datetime.fromtimestamp(stat.st_mtime),
                        'format': file_path.suffix.lower().lstrip('.')
                    })
            
            # Sort by creation time (newest first)
            files.sort(key=lambda x: x['created_at'], reverse=True)
            
            return files
            
        except Exception as e:
            self.logger.error("Failed to list export files", error=str(e))
            return []
    
    async def cleanup_old_exports(self, retention_days: int = None):
        """Clean up old export files."""
        try:
            retention_days = retention_days or config.export_retention_days
            cutoff_date = datetime.now() - timedelta(days=retention_days)
            
            deleted_count = 0
            
            for file_path in self.export_dir.glob('*'):
                if file_path.is_file():
                    file_time = datetime.fromtimestamp(file_path.stat().st_ctime)
                    if file_time < cutoff_date:
                        file_path.unlink()
                        deleted_count += 1
            
            self.logger.info("Export cleanup completed", 
                           deleted_files=deleted_count,
                           retention_days=retention_days)
            
        except Exception as e:
            self.logger.error("Export cleanup failed", error=str(e))
