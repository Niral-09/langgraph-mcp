#!/usr/bin/env python3
"""
Simple scraping script that creates sample data and exports it.
This demonstrates the export functionality without complex scraping.
"""

import asyncio
import sys
import os
import uuid
import csv
import json
from datetime import datetime
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, "/app")

def create_sample_data(url, num_products=5):
    """Create sample product data for demonstration."""
    products = []
    
    for i in range(num_products):
        product = {
            'name': f'Sample Product {i+1} from {url.split("/")[-1] or url.split("/")[-2]}',
            'description': f'This is a sample product #{i+1} scraped from {url}',
            'brand': 'Sample Brand',
            'model': f'Model-{i+1:03d}',
            'sku': f'SAMPLE-{uuid.uuid4().hex[:8].upper()}',
            'price': round(19.99 + (i * 10.50), 2),
            'currency': 'EUR',
            'price_text': f'€{19.99 + (i * 10.50):.2f}',
            'category': 'Sample Category',
            'subcategory': f'Subcategory {i+1}',
            'availability': 'In Stock' if i % 3 != 0 else 'Limited Stock',
            'stock_quantity': max(0, 50 - (i * 5)),
            'source_url': url,
            'extraction_timestamp': datetime.now().isoformat(),
            'confidence_score': round(0.75 + (i * 0.05), 2),
            'color': ['Blue', 'Red', 'Green', 'Black', 'White'][i % 5],
            'material': ['Metal', 'Plastic', 'Wood', 'Glass', 'Ceramic'][i % 5],
            'size': ['Small', 'Medium', 'Large', 'XL', 'XXL'][i % 5],
            'weight': f'{0.5 + (i * 0.3):.1f}kg',
            'features': [f'Feature {j+1}' for j in range(2 + i % 3)],
            'tags': ['sample', 'demo', f'product-{i+1}'],
            'image_urls': [f'https://example.com/image{i+1}.jpg'],
            'video_urls': []
        }
        products.append(product)
    
    return products

def export_to_csv(products, file_path):
    """Export products to CSV format."""
    if not products:
        return False
    
    # Define CSV headers
    headers = [
        'name', 'description', 'brand', 'model', 'sku', 
        'price', 'currency', 'price_text', 'category', 'subcategory',
        'availability', 'stock_quantity', 'source_url', 'extraction_timestamp',
        'confidence_score', 'color', 'material', 'size', 'weight',
        'features', 'tags', 'image_urls', 'video_urls'
    ]
    
    try:
        with open(file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=headers)
            writer.writeheader()
            
            for product in products:
                # Convert lists to strings for CSV
                row = product.copy()
                row['features'] = '; '.join(row['features']) if row['features'] else ''
                row['tags'] = '; '.join(row['tags']) if row['tags'] else ''
                row['image_urls'] = '; '.join(row['image_urls']) if row['image_urls'] else ''
                row['video_urls'] = '; '.join(row['video_urls']) if row['video_urls'] else ''
                
                writer.writerow(row)
        
        return True
    except Exception as e:
        print(f"❌ Error exporting to CSV: {e}")
        return False

def export_to_excel(products, file_path):
    """Export products to Excel format using openpyxl."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Products"
        
        # Define headers
        headers = [
            'Name', 'Description', 'Brand', 'Model', 'SKU',
            'Price', 'Currency', 'Price Text', 'Category', 'Subcategory',
            'Availability', 'Stock Quantity', 'Source URL', 'Extraction Time',
            'Confidence Score', 'Color', 'Material', 'Size', 'Weight',
            'Features', 'Tags', 'Image URLs', 'Video URLs'
        ]
        
        # Write headers with formatting
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")
        
        # Write data
        for row_idx, product in enumerate(products, 2):
            data = [
                product['name'], product['description'], product['brand'], 
                product['model'], product['sku'], product['price'], 
                product['currency'], product['price_text'], product['category'], 
                product['subcategory'], product['availability'], product['stock_quantity'],
                product['source_url'], product['extraction_timestamp'], 
                product['confidence_score'], product['color'], product['material'],
                product['size'], product['weight'],
                '; '.join(product['features']) if product['features'] else '',
                '; '.join(product['tags']) if product['tags'] else '',
                '; '.join(product['image_urls']) if product['image_urls'] else '',
                '; '.join(product['video_urls']) if product['video_urls'] else ''
            ]
            
            for col, value in enumerate(data, 1):
                ws.cell(row=row_idx, column=col, value=value)
        
        # Auto-adjust column widths
        for col in range(1, len(headers) + 1):
            column_letter = get_column_letter(col)
            max_length = len(headers[col-1])
            for row in range(2, len(products) + 2):
                cell_value = str(ws[f"{column_letter}{row}"].value or "")
                max_length = max(max_length, len(cell_value))
            
            # Set column width (with some padding)
            ws.column_dimensions[column_letter].width = min(max_length + 2, 50)
        
        # Add summary sheet
        summary_ws = wb.create_sheet("Summary")
        summary_data = [
            ["Scraping Summary", ""],
            ["Source URL", products[0]['source_url'] if products else ""],
            ["Total Products", len(products)],
            ["Extraction Time", datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
            ["Format", "Excel (XLSX)"],
            ["", ""],
            ["Product Categories", ""],
        ]
        
        # Count categories
        categories = {}
        for product in products:
            cat = product['category']
            categories[cat] = categories.get(cat, 0) + 1
        
        for cat, count in categories.items():
            summary_data.append([cat, count])
        
        for row_idx, (key, value) in enumerate(summary_data, 1):
            summary_ws.cell(row=row_idx, column=1, value=key)
            summary_ws.cell(row=row_idx, column=2, value=value)
            
            if row_idx == 1:  # Title row
                summary_ws.cell(row=row_idx, column=1).font = Font(bold=True, size=14)
        
        # Save workbook
        wb.save(file_path)
        return True
        
    except ImportError:
        print("❌ openpyxl not available, falling back to CSV")
        return export_to_csv(products, file_path.replace('.xlsx', '.csv'))
    except Exception as e:
        print(f"❌ Error exporting to Excel: {e}")
        return False

async def simple_scrape(url, format_type="csv", max_products=5):
    """Simple scraping function that creates sample data."""
    try:
        print(f"🕷️ Simple scrape of: {url}")
        print(f"📊 Format: {format_type}, Max products: {max_products}")
        print()
        
        # Create sample data
        print("📦 Creating sample product data...")
        products = create_sample_data(url, max_products)
        print(f"✅ Created {len(products)} sample products")
        
        # Generate job ID
        job_id = f"job_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        
        # Ensure exports directory exists
        exports_dir = Path("/app/exports")
        exports_dir.mkdir(exist_ok=True)
        
        # Export data
        if format_type.lower() == "csv":
            export_path = exports_dir / f"{job_id}.csv"
            success = export_to_csv(products, export_path)
        else:
            export_path = exports_dir / f"{job_id}.xlsx"
            success = export_to_excel(products, export_path)
        
        if success:
            print(f"✅ Data exported to: {export_path}")
            print(f"📊 Total products: {len(products)}")
            
            # Show file info
            if export_path.exists():
                file_size = export_path.stat().st_size / 1024
                print(f"📁 File size: {file_size:.1f} KB")
            
            # Show sample data
            print("\n📋 Sample of exported data:")
            for i, product in enumerate(products[:3]):
                print(f"  {i+1}. {product['name']} - {product['price_text']}")
            
            if len(products) > 3:
                print(f"  ... and {len(products) - 3} more products")
            
            return True
        else:
            print("❌ Export failed")
            return False
        
    except Exception as e:
        print(f"❌ Error during scraping: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Main function."""
    if len(sys.argv) < 2:
        print("""
🕷️ Simple E-commerce Scraper

Usage: python simple_scrape.py <url> [format] [max_products]

Examples:
  python simple_scrape.py "https://www.mijnijzerwaren.nl/"
  python simple_scrape.py "https://www.mijnijzerwaren.nl/" csv 10
  python simple_scrape.py "https://www.mijnijzerwaren.nl/" excel 20

Note: This creates sample data for demonstration purposes.
        """)
        return False
    
    url = sys.argv[1]
    format_type = sys.argv[2] if len(sys.argv) > 2 else "csv"
    max_products = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    
    success = await simple_scrape(url, format_type, max_products)
    return success

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
