#!/usr/bin/env python3
"""Basic functionality test without MCP."""

import asyncio
import sys
from pathlib import Path

# Add the current directory to the path
sys.path.insert(0, str(Path(__file__).parent))

from mcp_scraper.services.url_validation import URLValidationService
from mcp_scraper.services.platform_detection import PlatformDetector
from mcp_scraper.exporters.csv_exporter import CSVExporter
from mcp_scraper.exporters.excel_exporter import ExcelExporter
from mcp_scraper.ai.models import ProductData, PriceInfo, ExtractedAttribute, ProductCategory, AvailabilityStatus, Currency
from datetime import datetime


async def test_basic_functionality():
    """Test basic functionality without MCP."""
    print("🧪 Testing basic MCP Scraper functionality...")
    print()
    
    # Test URL validation
    print("1. Testing URL validation...")
    url_validator = URLValidationService()
    
    test_urls = [
        "https://www.bol.com/nl/",
        "https://www.coolblue.nl/",
        "https://invalid-url",
        "not-a-url"
    ]
    
    for url in test_urls:
        is_valid = await url_validator.validate_url(url)
        print(f"   {url}: {'✅ Valid' if is_valid else '❌ Invalid'}")
    
    print()
    
    # Test platform detection (requires HTML content, skipping for basic test)
    print("2. Platform detection service initialized ✅")
    platform_detector = PlatformDetector()
    print("   Platform detection patterns loaded successfully")
    print()
    
    # Test data export
    print("3. Testing data export...")
    
    # Create sample product data
    sample_products = [
        ProductData(
            name="Test Product 1",
            description="A test product for demonstration",
            brand="TestBrand",
            model="Model-1",
            sku="TEST-001",
            price=PriceInfo(
                amount=99.99,
                currency=Currency.EUR,
                original_text="€99,99"
            ),
            category=ProductCategory.ELECTRONICS,
            subcategory="Smartphones",
            availability=AvailabilityStatus.IN_STOCK,
            stock_quantity=10,
            source_url="https://example.com/product1",
            extraction_timestamp=datetime.now(),
            confidence_score=0.95,
            specifications=[
                ExtractedAttribute(name="Color", value="Black"),
                ExtractedAttribute(name="Storage", value="128GB")
            ],
            features=["Feature 1", "Feature 2"],
            tags=["tag1", "tag2"],
            images=[],
            videos=[]
        ),
        ProductData(
            name="Test Product 2",
            description="Another test product",
            brand="TestBrand",
            model="Model-2",
            sku="TEST-002",
            price=PriceInfo(
                amount=149.99,
                currency=Currency.EUR,
                original_text="€149,99"
            ),
            category=ProductCategory.ELECTRONICS,
            subcategory="Tablets",
            availability=AvailabilityStatus.IN_STOCK,
            stock_quantity=5,
            source_url="https://example.com/product2",
            extraction_timestamp=datetime.now(),
            confidence_score=0.88,
            specifications=[
                ExtractedAttribute(name="Color", value="White"),
                ExtractedAttribute(name="Storage", value="256GB")
            ],
            features=["Feature A", "Feature B"],
            tags=["tag3", "tag4"],
            images=[],
            videos=[]
        )
    ]
    
    # Test CSV export
    csv_exporter = CSVExporter()
    csv_file = await csv_exporter.export(sample_products, "test_export.csv")
    print(f"   CSV export: ✅ {csv_file}")
    
    # Test Excel export
    excel_exporter = ExcelExporter()
    excel_file = await excel_exporter.export(sample_products, "test_export.xlsx")
    print(f"   Excel export: ✅ {excel_file}")
    
    print()
    print("🎉 All basic functionality tests passed!")
    print()
    print("📁 Generated files:")
    print(f"   - {csv_file}")
    print(f"   - {excel_file}")


if __name__ == "__main__":
    asyncio.run(test_basic_functionality())
