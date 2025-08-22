"""E-commerce platform detection service."""

import re
from typing import Dict, List, Optional, Any
from bs4 import BeautifulSoup
from urllib.parse import urlparse

from ..monitoring.logger import Logger


class PlatformDetector:
    """Detects e-commerce platforms and provides platform-specific configurations."""
    
    def __init__(self):
        self.logger = Logger()
        
        # Platform detection patterns
        self.platform_patterns = {
            'shopify': {
                'indicators': [
                    'shopify',
                    'cdn.shopify.com',
                    'shopify-analytics',
                    'Shopify.theme',
                    'shopify_pay'
                ],
                'selectors': {
                    'product_container': '.product, .product-item, .grid-product',
                    'product_title': '.product-title, .product__title, h1, h2',
                    'product_price': '.price, .product-price, .money',
                    'product_image': '.product-image img, .product__image img',
                    'product_description': '.product-description, .product__description'
                }
            },
            'woocommerce': {
                'indicators': [
                    'woocommerce',
                    'wp-content',
                    'wc-',
                    'woocommerce-page',
                    'single-product'
                ],
                'selectors': {
                    'product_container': '.product, .woocommerce-product',
                    'product_title': '.product_title, .entry-title',
                    'product_price': '.price, .woocommerce-Price-amount',
                    'product_image': '.wp-post-image, .product-image img',
                    'product_description': '.woocommerce-product-details__short-description'
                }
            },
            'magento': {
                'indicators': [
                    'magento',
                    'mage',
                    'catalog/product',
                    'checkout/cart',
                    'Mage.Cookies'
                ],
                'selectors': {
                    'product_container': '.product-item, .item',
                    'product_title': '.product-item-name, .product-name',
                    'product_price': '.price, .regular-price',
                    'product_image': '.product-image-main img, .product-item-photo img',
                    'product_description': '.product-info-main .value'
                }
            },
            'prestashop': {
                'indicators': [
                    'prestashop',
                    'ps_',
                    'prestashop.com',
                    'blockcart',
                    'prestashop-core'
                ],
                'selectors': {
                    'product_container': '.product-miniature, .product',
                    'product_title': '.product-title, h3 a',
                    'product_price': '.price, .product-price',
                    'product_image': '.product-thumbnail img',
                    'product_description': '.product-description'
                }
            },
            'opencart': {
                'indicators': [
                    'opencart',
                    'catalog/view',
                    'product_id',
                    'route=product',
                    'common.js'
                ],
                'selectors': {
                    'product_container': '.product-layout, .product-thumb',
                    'product_title': '.caption h4, .name',
                    'product_price': '.price, .price-new',
                    'product_image': '.image img, .product-thumb img',
                    'product_description': '.description'
                }
            },
            'custom_dutch': {
                'indicators': [
                    'webwinkel',
                    'webshop',
                    'winkel',
                    'bestellen',
                    'winkelwagen'
                ],
                'selectors': {
                    'product_container': '.product, .artikel, .item',
                    'product_title': '.titel, .naam, h1, h2, h3',
                    'product_price': '.prijs, .price, .bedrag',
                    'product_image': '.afbeelding img, .foto img, .plaatje img',
                    'product_description': '.beschrijving, .omschrijving'
                }
            }
        }
        
        # Dutch-specific selectors for target sites
        self.dutch_site_configs = {
            'mijnijzerwaren.nl': {
                'product_container': '.product-item, .product',
                'product_title': '.product-name, .title',
                'product_price': '.price, .prijs',
                'product_image': '.product-image img',
                'pagination': '.pagination, .pager'
            },
            'gyzs.nl': {
                'product_container': '.product, .item',
                'product_title': '.product-title, h3',
                'product_price': '.price',
                'product_image': '.product-img img',
                'pagination': '.pagination'
            },
            'hevutools.nl': {
                'product_container': '.product-item',
                'product_title': '.product-name',
                'product_price': '.price',
                'product_image': '.product-image img',
                'pagination': '.pages'
            }
        }
    
    def detect_platform(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Detect e-commerce platform from HTML content."""
        try:
            content = str(soup).lower()
            domain = urlparse(url).netloc.lower()
            
            # Check for specific Dutch sites first
            if domain in self.dutch_site_configs:
                return {
                    'platform': 'custom_dutch',
                    'site_specific': domain,
                    'confidence': 1.0,
                    'selectors': self.dutch_site_configs[domain]
                }
            
            # Check for known platforms
            detected_platforms = []
            
            for platform, config in self.platform_patterns.items():
                score = 0
                indicators_found = []
                
                for indicator in config['indicators']:
                    if indicator.lower() in content:
                        score += 1
                        indicators_found.append(indicator)
                
                if score > 0:
                    confidence = min(score / len(config['indicators']), 1.0)
                    detected_platforms.append({
                        'platform': platform,
                        'confidence': confidence,
                        'indicators_found': indicators_found,
                        'selectors': config['selectors']
                    })
            
            # Return the platform with highest confidence
            if detected_platforms:
                best_platform = max(detected_platforms, key=lambda x: x['confidence'])
                self.logger.info("Platform detected", 
                               platform=best_platform['platform'],
                               confidence=best_platform['confidence'])
                return best_platform
            
            # Fallback to generic detection
            return self._generic_platform_detection(soup, url)
            
        except Exception as e:
            self.logger.error("Platform detection failed", url=url, error=str(e))
            return self._get_fallback_config()
    
    def get_selectors_for_platform(self, platform_info: Dict[str, Any]) -> Dict[str, str]:
        """Get CSS selectors for detected platform."""
        return platform_info.get('selectors', self._get_generic_selectors())
    
    def _generic_platform_detection(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Generic platform detection based on common patterns."""
        
        # Look for common e-commerce patterns
        generic_indicators = [
            'add to cart', 'toevoegen aan winkelwagen',
            'buy now', 'nu kopen',
            'product', 'artikel',
            'price', 'prijs',
            'shopping cart', 'winkelwagen'
        ]
        
        content = str(soup).lower()
        found_indicators = [ind for ind in generic_indicators if ind in content]
        
        confidence = len(found_indicators) / len(generic_indicators)
        
        return {
            'platform': 'generic',
            'confidence': confidence,
            'indicators_found': found_indicators,
            'selectors': self._get_generic_selectors()
        }
    
    def _get_generic_selectors(self) -> Dict[str, str]:
        """Get generic CSS selectors for unknown platforms."""
        return {
            'product_container': '.product, .item, .artikel, [data-product]',
            'product_title': 'h1, h2, h3, .title, .naam, .product-title',
            'product_price': '.price, .prijs, .bedrag, [data-price]',
            'product_image': 'img[src*="product"], img[alt*="product"], .product-image img',
            'product_description': '.description, .beschrijving, .omschrijving, p',
            'product_brand': '.brand, .merk, .fabrikant',
            'product_sku': '.sku, .artikelnummer, [data-sku]',
            'product_availability': '.stock, .voorraad, .availability'
        }
    
    def _get_fallback_config(self) -> Dict[str, Any]:
        """Get fallback configuration when detection fails."""
        return {
            'platform': 'unknown',
            'confidence': 0.0,
            'indicators_found': [],
            'selectors': self._get_generic_selectors()
        }
    
    def optimize_selectors_for_site(self, soup: BeautifulSoup, base_selectors: Dict[str, str]) -> Dict[str, str]:
        """Optimize selectors based on actual page structure."""
        optimized = base_selectors.copy()
        
        try:
            # Test and refine selectors based on what's actually found
            for selector_type, selector in base_selectors.items():
                elements = soup.select(selector)
                
                if not elements and selector_type == 'product_container':
                    # Try alternative product container selectors
                    alternatives = [
                        '[class*="product"]',
                        '[class*="item"]', 
                        '[class*="artikel"]',
                        'article',
                        '.grid-item'
                    ]
                    
                    for alt in alternatives:
                        if soup.select(alt):
                            optimized[selector_type] = alt
                            break
                
                elif not elements and selector_type == 'product_price':
                    # Try alternative price selectors
                    alternatives = [
                        '[class*="price"]',
                        '[class*="prijs"]',
                        '[data-price]',
                        'span:contains("€")',
                        '.money'
                    ]
                    
                    for alt in alternatives:
                        if soup.select(alt):
                            optimized[selector_type] = alt
                            break
            
            return optimized
            
        except Exception as e:
            self.logger.error("Selector optimization failed", error=str(e))
            return base_selectors
