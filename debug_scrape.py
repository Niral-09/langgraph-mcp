#!/usr/bin/env python3
"""
Debug scraping script to analyze website structure.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, "/app")

async def debug_scrape(url):
    """Debug scrape to analyze website structure."""
    try:
        print(f"🔍 Analyzing website structure: {url}")
        
        # Import core services
        from mcp_scraper.services.platform_detection import PlatformDetector
        import httpx
        from bs4 import BeautifulSoup
        
        # Get page content
        print("📄 Fetching page content...")
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            })
            soup = BeautifulSoup(response.content, 'html.parser')
        
        print(f"✅ Page loaded, status: {response.status_code}")
        print(f"📊 Page size: {len(response.content)} bytes")
        
        # Detect platform
        platform_detector = PlatformDetector()
        platform_info = platform_detector.detect_platform(soup, url)
        
        print(f"\n🏪 Platform Detection Results:")
        print(f"   Platform: {platform_info.get('platform', 'unknown')}")
        print(f"   Confidence: {platform_info.get('confidence', 0.0):.2f}")
        print(f"   Site specific: {platform_info.get('site_specific', 'N/A')}")
        
        # Get selectors for this platform
        selectors = platform_detector.get_selectors_for_platform(platform_info)
        print(f"\n🎯 Default Selectors:")
        for key, value in selectors.items():
            print(f"   {key}: {value}")
        
        # Test product containers
        container_selector = selectors.get('product_container', '.product')
        containers = soup.select(container_selector)
        print(f"\n📦 Product Containers Found: {len(containers)}")
        
        if containers:
            print(f"\n🔍 Analyzing first few containers:")
            for i, container in enumerate(containers[:3]):
                print(f"\n--- Container {i+1} ---")
                
                # Try to find title
                title_selectors = [
                    selectors.get('product_title', 'h1, h2, h3'),
                    'h1', 'h2', 'h3', 'h4',
                    '.product-title', '.title', '.name',
                    'a[title]', 'a'
                ]
                
                title_found = False
                for title_sel in title_selectors:
                    title_elem = container.select_one(title_sel)
                    if title_elem and title_elem.get_text().strip():
                        print(f"   Title ({title_sel}): {title_elem.get_text().strip()[:100]}")
                        title_found = True
                        break
                
                if not title_found:
                    print("   Title: NOT FOUND")
                
                # Try to find price
                price_selectors = [
                    selectors.get('product_price', '.price'),
                    '.price', '.prijs', '.bedrag',
                    '.product-price', '.price-current',
                    '[class*="price"]', '[class*="prijs"]'
                ]
                
                price_found = False
                for price_sel in price_selectors:
                    price_elem = container.select_one(price_sel)
                    if price_elem and price_elem.get_text().strip():
                        print(f"   Price ({price_sel}): {price_elem.get_text().strip()}")
                        price_found = True
                        break
                
                if not price_found:
                    print("   Price: NOT FOUND")
                
                # Show container HTML structure (first 200 chars)
                container_html = str(container)[:200] + "..." if len(str(container)) > 200 else str(container)
                print(f"   HTML: {container_html}")
        
        # Try alternative selectors
        print(f"\n🔧 Testing Alternative Selectors:")
        
        alt_selectors = [
            '.product-item',
            '.product',
            '.item',
            '.artikel',
            '[data-product]',
            '.grid-item',
            '.product-miniature'
        ]
        
        for sel in alt_selectors:
            elements = soup.select(sel)
            if elements:
                print(f"   {sel}: {len(elements)} elements found")
                
                # Check first element for content
                first_elem = elements[0]
                text_content = first_elem.get_text().strip()[:100]
                if text_content:
                    print(f"      Sample text: {text_content}")
        
        # Look for common Dutch e-commerce indicators
        print(f"\n🇳🇱 Dutch E-commerce Indicators:")
        dutch_indicators = [
            'winkelwagen', 'bestellen', 'toevoegen', 'kopen',
            'prijs', 'euro', '€', 'incl', 'btw'
        ]
        
        page_text = soup.get_text().lower()
        for indicator in dutch_indicators:
            if indicator in page_text:
                print(f"   ✅ Found: {indicator}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Main function."""
    if len(sys.argv) < 2:
        print("""
🔍 Website Structure Analyzer

Usage: python debug_scrape.py <url>

Example:
  python debug_scrape.py "https://www.mijnijzerwaren.nl/"
        """)
        return False
    
    url = sys.argv[1]
    success = await debug_scrape(url)
    return success

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
