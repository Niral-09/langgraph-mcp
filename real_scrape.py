#!/usr/bin/env python3
"""
Real scraping script using Playwright for dynamic content.
"""

import asyncio
import sys
import os
import uuid
import csv
import json
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright

# Add the app directory to Python path
sys.path.insert(0, "/app")

async def real_scrape(url, format_type="csv", max_products=50):
    """Real scraping using Playwright for dynamic content."""
    try:
        print(f"🕷️ Real scrape of: {url}")
        print(f"📊 Format: {format_type}, Max products: {max_products}")
        print()
        
        # Initialize Playwright
        playwright = await async_playwright().start()
        browser = await playwright.chromium.launch(
            headless=True,
            args=[
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-accelerated-2d-canvas',
                '--no-first-run',
                '--no-zygote',
                '--disable-gpu'
            ]
        )
        
        page = await browser.new_page(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        )
        
        # Navigate to URL
        print("🌐 Loading page...")
        await page.goto(url, wait_until='networkidle')
        
        # Wait for content to load
        await page.wait_for_timeout(3000)
        
        # Try to find products using multiple strategies
        products = []
        
        # Strategy 1: Look for common product selectors
        selectors_to_try = [
            '.product-miniature',
            '.product-item',
            '.product',
            '.item',
            '[data-id-product]',
            '.js-product-miniature',
            '.product-container',
            '.grid-item',
            '.catalog-item'
        ]
        
        product_elements = []
        for selector in selectors_to_try:
            elements = await page.query_selector_all(selector)
            if elements:
                print(f"✅ Found {len(elements)} elements with selector: {selector}")
                product_elements = elements
                break
        
        if not product_elements:
            print("⚠️ No product elements found with common selectors")
            print("🔍 Trying to find any elements with product-related attributes...")
            
            # Try to find elements with product-related attributes
            product_elements = await page.query_selector_all('[data-id-product], [data-product], .product, [class*="product"]')
            
            if product_elements:
                print(f"✅ Found {len(product_elements)} elements with product attributes")
        
        if not product_elements:
            print("❌ No product elements found. Trying to scroll and wait for dynamic content...")
            
            # Try scrolling to trigger lazy loading
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(2000)
            
            # Try again
            for selector in selectors_to_try:
                elements = await page.query_selector_all(selector)
                if elements:
                    print(f"✅ After scrolling, found {len(elements)} elements with selector: {selector}")
                    product_elements = elements
                    break
        
        # Extract product data
        if product_elements:
            print(f"📦 Extracting data from {len(product_elements)} product elements...")
            
            for i, element in enumerate(product_elements[:max_products]):
                try:
                    # Extract product name
                    name = None
                    name_selectors = [
                        'h3 a', 'h2 a', 'h1', '.product-title', '.title',
                        'a[title]', 'a', '.product-name', '.name',
                        '[data-product-name]', '.product-link'
                    ]
                    for name_sel in name_selectors:
                        name_elem = await element.query_selector(name_sel)
                        if name_elem:
                            name = await name_elem.inner_text()
                            if name and name.strip():
                                name = name.strip()
                                break

                    if not name or len(name.strip()) < 3:
                        # Try getting title from link
                        link_elem = await element.query_selector('a')
                        if link_elem:
                            title_attr = await link_elem.get_attribute('title')
                            if title_attr and title_attr.strip():
                                name = title_attr.strip()
                            else:
                                # Try getting text from the link itself
                                link_text = await link_elem.inner_text()
                                if link_text and link_text.strip():
                                    name = link_text.strip()

                    # If still no name, try to extract from image alt text
                    if not name or len(name.strip()) < 3:
                        img_elem = await element.query_selector('img')
                        if img_elem:
                            alt_text = await img_elem.get_attribute('alt')
                            if alt_text and alt_text.strip() and len(alt_text.strip()) > 3:
                                name = alt_text.strip()
                    
                    # Extract price
                    price = None
                    price_text = None
                    price_selectors = ['.price', '.prijs', '.product-price', '[data-price]', '.money', '.amount']
                    for price_sel in price_selectors:
                        price_elem = await element.query_selector(price_sel)
                        if price_elem:
                            price_text = await price_elem.inner_text()
                            if price_text and price_text.strip():
                                price_text = price_text.strip()
                                # Extract numeric price
                                import re
                                price_match = re.search(r'[\d,]+\.?\d*', price_text.replace(',', '.'))
                                if price_match:
                                    try:
                                        price = float(price_match.group().replace(',', '.'))
                                        break
                                    except:
                                        pass
                    
                    # Extract image URL
                    image_url = None
                    img_elem = await element.query_selector('img')
                    if img_elem:
                        image_url = await img_elem.get_attribute('src')
                        if image_url and not image_url.startswith('http'):
                            from urllib.parse import urljoin
                            image_url = urljoin(url, image_url)
                    
                    # Extract product URL
                    product_url = None
                    link_elem = await element.query_selector('a')
                    if link_elem:
                        product_url = await link_elem.get_attribute('href')
                        if product_url and not product_url.startswith('http'):
                            from urllib.parse import urljoin
                            product_url = urljoin(url, product_url)
                    
                    # Only add product if we have at least a name (and it's not just whitespace)
                    if name and name.strip() and len(name.strip()) > 2:
                        product = {
                            'name': name,
                            'description': f'Product from {url}',
                            'brand': 'Unknown',
                            'model': f'Model-{i+1:03d}',
                            'sku': f'REAL-{uuid.uuid4().hex[:8].upper()}',
                            'price': price or 0.0,
                            'currency': 'EUR',
                            'price_text': price_text or 'N/A',
                            'category': 'Hardware',
                            'subcategory': 'Tools',
                            'availability': 'Available',
                            'stock_quantity': 1,
                            'source_url': product_url or url,
                            'extraction_timestamp': datetime.now().isoformat(),
                            'confidence_score': 0.85,
                            'color': 'N/A',
                            'material': 'N/A',
                            'size': 'N/A',
                            'weight': 'N/A',
                            'features': ['Real product'],
                            'tags': ['scraped', 'real'],
                            'image_urls': [image_url] if image_url else [],
                            'video_urls': []
                        }
                        products.append(product)
                        
                        if len(products) % 10 == 0:
                            print(f"   Extracted {len(products)} products so far...")
                
                except Exception as e:
                    print(f"   ⚠️ Error extracting product {i+1}: {e}")
                    continue
        
        await browser.close()
        
        if not products:
            print("❌ No products could be extracted")
            return False
        
        print(f"✅ Successfully extracted {len(products)} real products!")
        
        # Export data
        job_id = f"real_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        exports_dir = Path("/app/exports")
        exports_dir.mkdir(exist_ok=True)
        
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
            for i, product in enumerate(products[:5]):
                print(f"  {i+1}. {product['name']} - {product['price_text']}")
            
            if len(products) > 5:
                print(f"  ... and {len(products) - 5} more products")
            
            return True
        else:
            print("❌ Export failed")
            return False
        
    except Exception as e:
        print(f"❌ Error during scraping: {e}")
        import traceback
        traceback.print_exc()
        return False

def export_to_csv(products, file_path):
    """Export products to CSV format."""
    try:
        headers = [
            'name', 'description', 'brand', 'model', 'sku', 
            'price', 'currency', 'price_text', 'category', 'subcategory',
            'availability', 'stock_quantity', 'source_url', 'extraction_timestamp',
            'confidence_score', 'color', 'material', 'size', 'weight',
            'features', 'tags', 'image_urls', 'video_urls'
        ]
        
        with open(file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=headers)
            writer.writeheader()
            
            for product in products:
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
    """Export products to Excel format."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Real Products"
        
        headers = [
            'Name', 'Description', 'Brand', 'Model', 'SKU',
            'Price', 'Currency', 'Price Text', 'Category', 'Subcategory',
            'Availability', 'Stock Quantity', 'Source URL', 'Extraction Time',
            'Confidence Score', 'Color', 'Material', 'Size', 'Weight',
            'Features', 'Tags', 'Image URLs', 'Video URLs'
        ]
        
        # Write headers
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
        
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
        
        wb.save(file_path)
        return True
        
    except Exception as e:
        print(f"❌ Error exporting to Excel: {e}")
        return False

async def main():
    """Main function."""
    if len(sys.argv) < 2:
        print("""
🕷️ Real E-commerce Scraper

Usage: python real_scrape.py <url> [format] [max_products]

Examples:
  python real_scrape.py "https://www.mijnijzerwaren.nl/"
  python real_scrape.py "https://www.mijnijzerwaren.nl/" csv 20
  python real_scrape.py "https://www.mijnijzerwaren.nl/" excel 50
        """)
        return False
    
    url = sys.argv[1]
    format_type = sys.argv[2] if len(sys.argv) > 2 else "csv"
    max_products = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    
    success = await real_scrape(url, format_type, max_products)
    return success

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
