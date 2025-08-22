"""URL validation and preprocessing service."""

import re
import asyncio
from typing import Optional, Dict, Any, List
from urllib.parse import urlparse, urljoin
import httpx
from bs4 import BeautifulSoup

from ..utils.config import config
from ..monitoring.logger import Logger


class URLValidationService:
    """Service for validating and preprocessing e-commerce URLs."""
    
    def __init__(self):
        self.logger = Logger()
        self.supported_domains = [
            "mijnijzerwaren.nl",
            "gyzs.nl", 
            "hevutools.nl",
            "onlinedeurbeslagshop.nl",
            "groenhart.nl",
            "dozon.nl",
            "deurbeslag-en-meer.nl",
            "wovar.nl"
        ]
        
        # Common e-commerce indicators
        self.ecommerce_indicators = [
            "shop", "store", "cart", "product", "buy", "price",
            "winkel", "webshop", "bestellen", "kopen", "prijs"  # Dutch terms
        ]
    
    async def validate_url(self, url: str) -> bool:
        """Validate if URL is accessible and appears to be e-commerce."""
        try:
            # Basic URL validation
            if not self._is_valid_url_format(url):
                self.logger.warning("Invalid URL format", url=url)
                return False
            
            # Check if URL is accessible
            if not await self._is_url_accessible(url):
                self.logger.warning("URL not accessible", url=url)
                return False
            
            # Check if it appears to be e-commerce
            if not await self._is_ecommerce_site(url):
                self.logger.warning("URL does not appear to be e-commerce", url=url)
                return False
            
            self.logger.info("URL validation successful", url=url)
            return True
            
        except Exception as e:
            self.logger.error("URL validation failed", url=url, error=str(e))
            return False
    
    async def preprocess_url(self, url: str) -> str:
        """Preprocess URL for optimal scraping."""
        try:
            # Normalize URL
            url = self._normalize_url(url)
            
            # Add pagination parameters if needed
            url = await self._add_pagination_params(url)
            
            # Remove tracking parameters
            url = self._remove_tracking_params(url)
            
            self.logger.info("URL preprocessing completed", original_url=url, processed_url=url)
            return url
            
        except Exception as e:
            self.logger.error("URL preprocessing failed", url=url, error=str(e))
            return url
    
    async def get_url_metadata(self, url: str) -> Dict[str, Any]:
        """Extract metadata from URL."""
        try:
            async with httpx.AsyncClient(timeout=config.scraping_timeout) as client:
                response = await client.get(url, headers=self._get_headers())
                
                if response.status_code != 200:
                    raise Exception(f"HTTP {response.status_code}")
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                metadata = {
                    "title": self._extract_title(soup),
                    "description": self._extract_description(soup),
                    "platform": await self._detect_platform(soup, url),
                    "language": self._detect_language(soup),
                    "has_products": await self._has_product_listings(soup),
                    "estimated_products": await self._estimate_product_count(soup),
                    "pagination_type": await self._detect_pagination_type(soup)
                }
                
                return metadata
                
        except Exception as e:
            self.logger.error("Failed to extract URL metadata", url=url, error=str(e))
            return {}
    
    def _is_valid_url_format(self, url: str) -> bool:
        """Check if URL has valid format."""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    async def _is_url_accessible(self, url: str) -> bool:
        """Check if URL is accessible."""
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.head(url, headers=self._get_headers())
                return response.status_code < 400
        except:
            return False
    
    async def _is_ecommerce_site(self, url: str) -> bool:
        """Check if URL appears to be an e-commerce site."""
        try:
            # Check if domain is in supported list
            domain = urlparse(url).netloc.lower()
            if any(supported in domain for supported in self.supported_domains):
                return True
            
            # Check page content for e-commerce indicators
            async with httpx.AsyncClient(timeout=config.scraping_timeout) as client:
                response = await client.get(url, headers=self._get_headers())
                
                if response.status_code != 200:
                    return False
                
                content = response.text.lower()
                
                # Check for e-commerce indicators
                indicator_count = sum(1 for indicator in self.ecommerce_indicators 
                                    if indicator in content)
                
                return indicator_count >= 2
                
        except:
            return False
    
    def _normalize_url(self, url: str) -> str:
        """Normalize URL format."""
        # Add protocol if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        # Remove fragment
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
    
    async def _add_pagination_params(self, url: str) -> str:
        """Add pagination parameters for better product discovery."""
        # This would be customized per platform
        return url
    
    def _remove_tracking_params(self, url: str) -> str:
        """Remove tracking and analytics parameters."""
        tracking_params = [
            'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content',
            'gclid', 'fbclid', 'ref', 'source'
        ]
        
        parsed = urlparse(url)
        if parsed.query:
            query_params = []
            for param in parsed.query.split('&'):
                if '=' in param:
                    key = param.split('=')[0]
                    if key not in tracking_params:
                        query_params.append(param)
            
            new_query = '&'.join(query_params)
            return f"{parsed.scheme}://{parsed.netloc}{parsed.path}{'?' + new_query if new_query else ''}"
        
        return url
    
    def _get_headers(self) -> Dict[str, str]:
        """Get HTTP headers for requests."""
        return {
            'User-Agent': config.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'nl-NL,nl;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract page title."""
        title_tag = soup.find('title')
        return title_tag.get_text().strip() if title_tag else None
    
    def _extract_description(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract page description."""
        desc_tag = soup.find('meta', attrs={'name': 'description'})
        return desc_tag.get('content', '').strip() if desc_tag else None
    
    async def _detect_platform(self, soup: BeautifulSoup, url: str) -> str:
        """Detect e-commerce platform."""
        content = str(soup).lower()
        
        # Platform detection patterns
        platforms = {
            'shopify': ['shopify', 'cdn.shopify.com'],
            'woocommerce': ['woocommerce', 'wp-content'],
            'magento': ['magento', 'mage'],
            'prestashop': ['prestashop', 'prestashop'],
            'opencart': ['opencart', 'catalog/view'],
            'custom': []
        }
        
        for platform, indicators in platforms.items():
            if any(indicator in content for indicator in indicators):
                return platform
        
        return 'unknown'
    
    def _detect_language(self, soup: BeautifulSoup) -> str:
        """Detect page language."""
        # Check html lang attribute
        html_tag = soup.find('html')
        if html_tag and html_tag.get('lang'):
            return html_tag.get('lang')[:2]
        
        # Check meta language
        lang_meta = soup.find('meta', attrs={'http-equiv': 'content-language'})
        if lang_meta:
            return lang_meta.get('content', 'en')[:2]
        
        return 'nl'  # Default to Dutch for target sites
    
    async def _has_product_listings(self, soup: BeautifulSoup) -> bool:
        """Check if page has product listings."""
        product_indicators = [
            '.product', '.item', '.listing', 
            '[data-product]', '.product-item',
            '.artikel', '.product-card'  # Dutch terms
        ]
        
        for selector in product_indicators:
            if soup.select(selector):
                return True
        
        return False
    
    async def _estimate_product_count(self, soup: BeautifulSoup) -> int:
        """Estimate number of products on page."""
        product_selectors = [
            '.product', '.item', '.listing',
            '[data-product]', '.product-item',
            '.artikel', '.product-card'
        ]
        
        max_count = 0
        for selector in product_selectors:
            count = len(soup.select(selector))
            max_count = max(max_count, count)
        
        return max_count
    
    async def _detect_pagination_type(self, soup: BeautifulSoup) -> str:
        """Detect pagination type."""
        if soup.select('.pagination, .pager, .page-numbers'):
            return 'numbered'
        elif soup.select('[data-infinite], .infinite-scroll'):
            return 'infinite'
        elif soup.select('.load-more, .meer-laden'):
            return 'load_more'
        else:
            return 'none'
