"""Main web scraping service using Playwright."""

import asyncio
import random
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse
from playwright.async_api import async_playwright, Page, Browser
from bs4 import BeautifulSoup
import httpx

from ..ai.models import ProductData, PriceInfo, Currency, AvailabilityStatus, ProductCategory
from ..services.platform_detection import PlatformDetector
from ..utils.config import config
from ..monitoring.logger import Logger


class ScrapingService:
    """Main service for scraping e-commerce websites."""
    
    def __init__(self):
        self.logger = Logger()
        self.platform_detector = PlatformDetector()
        self.browser: Optional[Browser] = None
        
    async def scrape_products(self, url: str, max_products: int = 100) -> List[ProductData]:
        """Scrape products from an e-commerce URL."""
        try:
            self.logger.info("Starting product scraping", url=url, max_products=max_products)
            
            # Initialize browser
            await self._init_browser()
            
            # Create new page
            page = await self.browser.new_page()
            
            # Configure page
            await self._configure_page(page)
            
            # Navigate to URL
            await page.goto(url, wait_until='networkidle')
            
            # Wait for dynamic content
            await self._wait_for_content(page)
            
            # Get page content
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            # Detect platform
            platform_info = self.platform_detector.detect_platform(soup, url)
            selectors = self.platform_detector.get_selectors_for_platform(platform_info)
            
            # Optimize selectors for this specific page
            selectors = self.platform_detector.optimize_selectors_for_site(soup, selectors)
            
            self.logger.info("Platform detected", 
                           platform=platform_info.get('platform'),
                           confidence=platform_info.get('confidence'))
            
            # Extract products
            products = await self._extract_products(page, soup, selectors, url, max_products)
            
            # Handle pagination if needed
            if len(products) < max_products:
                additional_products = await self._handle_pagination(page, selectors, url, max_products - len(products))
                products.extend(additional_products)
            
            await page.close()
            
            self.logger.info("Product scraping completed", 
                           url=url, 
                           products_found=len(products))
            
            return products[:max_products]
            
        except Exception as e:
            self.logger.error("Product scraping failed", url=url, error=str(e))
            raise
        
        finally:
            if self.browser:
                await self.browser.close()
    
    async def _init_browser(self):
        """Initialize Playwright browser."""
        playwright = await async_playwright().start()
        
        self.browser = await playwright.chromium.launch(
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
    
    async def _configure_page(self, page: Page):
        """Configure page settings for optimal scraping."""
        # Set viewport
        await page.set_viewport_size({"width": 1920, "height": 1080})
        
        # Set user agent
        await page.set_extra_http_headers({
            'User-Agent': config.user_agent,
            'Accept-Language': 'nl-NL,nl;q=0.9,en;q=0.8',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
        })
        
        # Block unnecessary resources to speed up loading
        await page.route("**/*.{png,jpg,jpeg,gif,svg,css,woff,woff2}", lambda route: route.abort())
        
        # Handle JavaScript errors gracefully
        page.on("pageerror", lambda error: self.logger.warning("Page error", error=str(error)))
    
    async def _wait_for_content(self, page: Page):
        """Wait for dynamic content to load."""
        try:
            # Wait for common loading indicators to disappear
            await page.wait_for_function(
                "() => !document.querySelector('.loading, .spinner, .loader')",
                timeout=10000
            )
        except:
            pass
        
        # Additional wait for content
        await asyncio.sleep(random.uniform(1, 3))
    
    async def _extract_products(self, page: Page, soup: BeautifulSoup, selectors: Dict[str, str], 
                              base_url: str, max_products: int) -> List[ProductData]:
        """Extract product data from the page."""
        products = []
        
        try:
            # Find product containers
            product_containers = soup.select(selectors.get('product_container', '.product'))
            
            self.logger.info("Found product containers", count=len(product_containers))
            
            for i, container in enumerate(product_containers[:max_products]):
                try:
                    product = await self._extract_single_product(container, selectors, base_url)
                    if product:
                        products.append(product)
                        
                        # Add delay between extractions
                        if i % 10 == 0:
                            await asyncio.sleep(random.uniform(0.5, 1.5))
                            
                except Exception as e:
                    self.logger.warning("Failed to extract product", index=i, error=str(e))
                    continue
            
            return products
            
        except Exception as e:
            self.logger.error("Product extraction failed", error=str(e))
            return products
    
    async def _extract_single_product(self, container, selectors: Dict[str, str], base_url: str) -> Optional[ProductData]:
        """Extract data for a single product."""
        try:
            # Extract basic information
            name = self._extract_text(container, selectors.get('product_title', 'h1, h2, h3'))
            if not name:
                return None
            
            # Extract price
            price_info = self._extract_price(container, selectors.get('product_price', '.price'))
            
            # Extract description
            description = self._extract_text(container, selectors.get('product_description', '.description'))
            
            # Extract brand
            brand = self._extract_text(container, selectors.get('product_brand', '.brand'))
            
            # Extract SKU
            sku = self._extract_text(container, selectors.get('product_sku', '.sku'))
            
            # Extract images
            images = self._extract_images(container, selectors.get('product_image', 'img'), base_url)
            
            # Extract availability
            availability = self._extract_availability(container, selectors.get('product_availability', '.stock'))
            
            # Determine category (basic classification)
            category = self._classify_product(name, description)
            
            # Create product data
            product = ProductData(
                name=name.strip(),
                description=description.strip() if description else None,
                brand=brand.strip() if brand else None,
                sku=sku.strip() if sku else None,
                price=price_info,
                category=category,
                availability=availability,
                images=images,
                source_url=base_url,
                confidence_score=self._calculate_confidence(name, price_info, description)
            )
            
            return product
            
        except Exception as e:
            self.logger.warning("Single product extraction failed", error=str(e))
            return None
    
    def _extract_text(self, container, selector: str) -> Optional[str]:
        """Extract text from container using selector."""
        try:
            element = container.select_one(selector)
            if element:
                return element.get_text().strip()
        except:
            pass
        return None
    
    def _extract_price(self, container, selector: str) -> Optional[PriceInfo]:
        """Extract price information."""
        try:
            price_element = container.select_one(selector)
            if not price_element:
                return None
            
            price_text = price_element.get_text().strip()
            
            # Extract numeric price
            import re
            price_match = re.search(r'[\d,]+\.?\d*', price_text.replace(',', '.'))
            
            if price_match:
                amount = float(price_match.group().replace(',', '.'))
                
                # Determine currency
                currency = Currency.EUR
                if '$' in price_text:
                    currency = Currency.USD
                elif '£' in price_text:
                    currency = Currency.GBP
                
                return PriceInfo(
                    amount=amount,
                    currency=currency,
                    original_text=price_text
                )
        
        except Exception as e:
            self.logger.warning("Price extraction failed", error=str(e))
        
        return None
    
    def _extract_images(self, container, selector: str, base_url: str) -> List[str]:
        """Extract product images."""
        images = []
        
        try:
            img_elements = container.select(selector)
            
            for img in img_elements:
                src = img.get('src') or img.get('data-src') or img.get('data-lazy')
                if src:
                    # Convert relative URLs to absolute
                    if src.startswith('//'):
                        src = 'https:' + src
                    elif src.startswith('/'):
                        src = urljoin(base_url, src)
                    
                    if src.startswith('http'):
                        images.append(src)
        
        except Exception as e:
            self.logger.warning("Image extraction failed", error=str(e))
        
        return images[:5]  # Limit to 5 images
    
    def _extract_availability(self, container, selector: str) -> AvailabilityStatus:
        """Extract availability status."""
        try:
            availability_element = container.select_one(selector)
            if availability_element:
                text = availability_element.get_text().lower()
                
                if any(term in text for term in ['in stock', 'op voorraad', 'beschikbaar']):
                    return AvailabilityStatus.IN_STOCK
                elif any(term in text for term in ['out of stock', 'niet op voorraad', 'uitverkocht']):
                    return AvailabilityStatus.OUT_OF_STOCK
                elif any(term in text for term in ['limited', 'beperkt', 'laatste']):
                    return AvailabilityStatus.LIMITED_STOCK
        
        except:
            pass
        
        return AvailabilityStatus.UNKNOWN
    
    def _classify_product(self, name: str, description: str) -> ProductCategory:
        """Basic product classification."""
        text = (name + ' ' + (description or '')).lower()
        
        if any(term in text for term in ['tool', 'gereedschap', 'boormachine', 'zaag']):
            return ProductCategory.TOOLS
        elif any(term in text for term in ['deur', 'slot', 'beslag', 'scharnieren']):
            return ProductCategory.DOOR_HARDWARE
        elif any(term in text for term in ['tuin', 'garden', 'plant', 'bloem']):
            return ProductCategory.GARDEN
        elif any(term in text for term in ['bouw', 'construction', 'cement', 'steen']):
            return ProductCategory.CONSTRUCTION
        elif any(term in text for term in ['ijzer', 'hardware', 'bout', 'schroef']):
            return ProductCategory.HARDWARE
        else:
            return ProductCategory.OTHER
    
    def _calculate_confidence(self, name: str, price: Optional[PriceInfo], description: Optional[str]) -> float:
        """Calculate extraction confidence score."""
        score = 0.0
        
        if name:
            score += 0.4
        if price and price.amount:
            score += 0.3
        if description:
            score += 0.2
        
        # Bonus for complete data
        if name and price and description:
            score += 0.1
        
        return min(score, 1.0)
    
    async def _handle_pagination(self, page: Page, selectors: Dict[str, str], 
                                base_url: str, remaining_products: int) -> List[ProductData]:
        """Handle pagination to get more products."""
        products = []
        
        try:
            # Look for pagination elements
            pagination_selectors = [
                '.pagination a[href]',
                '.pager a[href]',
                '.page-numbers a[href]',
                'a:contains("Next")',
                'a:contains("Volgende")'
            ]
            
            for selector in pagination_selectors:
                try:
                    next_button = await page.query_selector(selector)
                    if next_button:
                        await next_button.click()
                        await self._wait_for_content(page)
                        
                        # Extract products from new page
                        content = await page.content()
                        soup = BeautifulSoup(content, 'html.parser')
                        
                        page_products = await self._extract_products(
                            page, soup, selectors, base_url, remaining_products
                        )
                        
                        products.extend(page_products)
                        
                        if len(products) >= remaining_products:
                            break
                        
                        break  # Found working pagination
                
                except:
                    continue
        
        except Exception as e:
            self.logger.warning("Pagination handling failed", error=str(e))
        
        return products
