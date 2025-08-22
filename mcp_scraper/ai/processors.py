"""Text and data processing utilities for AI extraction."""

import re
from typing import Optional, List
from bs4 import BeautifulSoup, NavigableString

from .models import PriceInfo, Currency
from ..monitoring.logger import Logger


class TextProcessor:
    """Processes and cleans text for AI extraction."""
    
    def __init__(self):
        self.logger = Logger()
        
        # Dutch stop words and common e-commerce terms to filter
        self.dutch_stop_words = {
            'de', 'het', 'een', 'en', 'van', 'te', 'dat', 'die', 'in', 'voor',
            'op', 'met', 'als', 'zijn', 'er', 'maar', 'om', 'door', 'over',
            'ze', 'uit', 'aan', 'bij', 'nog', 'kan', 'al', 'zou', 'meer'
        }
        
        # Common e-commerce noise words
        self.noise_words = {
            'kopen', 'bestellen', 'winkel', 'shop', 'store', 'cart', 'basket',
            'checkout', 'payment', 'shipping', 'delivery', 'verzending',
            'betaling', 'winkelwagen', 'bestelproces'
        }
    
    def clean_html_text(self, soup: BeautifulSoup) -> str:
        """Clean and extract meaningful text from HTML."""
        try:
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Remove navigation and menu elements
            for nav in soup.select('.nav, .menu, .navigation, .breadcrumb'):
                nav.decompose()
            
            # Remove ads and promotional content
            for ad in soup.select('.ad, .advertisement, .promo, .banner'):
                ad.decompose()
            
            # Extract text from main content areas
            main_content = soup.select_one('main, .main, .content, .product-details')
            if main_content:
                text = main_content.get_text()
            else:
                text = soup.get_text()
            
            # Clean the text
            return self._clean_text(text)
            
        except Exception as e:
            self.logger.error("HTML text cleaning failed", error=str(e))
            return ""
    
    def clean_product_name(self, name: str) -> str:
        """Clean and normalize product name."""
        if not name:
            return ""
        
        # Remove extra whitespace
        name = re.sub(r'\s+', ' ', name).strip()
        
        # Remove common prefixes/suffixes
        prefixes_to_remove = [
            r'^(koop|kopen|bestellen?)\s+',
            r'^(product|artikel):\s*',
            r'^(nieuw|new):\s*'
        ]
        
        for prefix in prefixes_to_remove:
            name = re.sub(prefix, '', name, flags=re.IGNORECASE)
        
        # Remove trailing noise
        suffixes_to_remove = [
            r'\s*-\s*(kopen|bestellen|shop)$',
            r'\s*\|\s*.*$',  # Remove everything after |
            r'\s*-\s*.*winkel.*$'
        ]
        
        for suffix in suffixes_to_remove:
            name = re.sub(suffix, '', name, flags=re.IGNORECASE)
        
        return name.strip()
    
    def clean_description(self, description: str) -> str:
        """Clean and normalize product description."""
        if not description:
            return ""
        
        # Remove HTML entities
        description = re.sub(r'&[a-zA-Z0-9#]+;', ' ', description)
        
        # Remove extra whitespace and newlines
        description = re.sub(r'\s+', ' ', description).strip()
        
        # Remove promotional text
        promo_patterns = [
            r'gratis verzending.*?(?=\.|$)',
            r'nu bestellen.*?(?=\.|$)',
            r'direct leverbaar.*?(?=\.|$)',
            r'op werkdagen.*?(?=\.|$)'
        ]
        
        for pattern in promo_patterns:
            description = re.sub(pattern, '', description, flags=re.IGNORECASE)
        
        # Limit length
        if len(description) > 1000:
            description = description[:1000] + "..."
        
        return description.strip()
    
    def extract_key_phrases(self, text: str) -> List[str]:
        """Extract key phrases from text."""
        if not text:
            return []
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove punctuation except hyphens and periods in numbers
        text = re.sub(r'[^\w\s\-\.]', ' ', text)
        
        # Split into words
        words = text.split()
        
        # Filter out stop words and noise
        filtered_words = [
            word for word in words 
            if (word not in self.dutch_stop_words and 
                word not in self.noise_words and 
                len(word) > 2)
        ]
        
        # Extract phrases (2-3 word combinations)
        phrases = []
        for i in range(len(filtered_words) - 1):
            # Two-word phrases
            phrase = f"{filtered_words[i]} {filtered_words[i+1]}"
            if len(phrase) > 5:
                phrases.append(phrase)
            
            # Three-word phrases
            if i < len(filtered_words) - 2:
                phrase = f"{filtered_words[i]} {filtered_words[i+1]} {filtered_words[i+2]}"
                if len(phrase) > 8:
                    phrases.append(phrase)
        
        return list(set(phrases))[:20]  # Return unique phrases, max 20
    
    def normalize_text(self, text: str) -> str:
        """Normalize text for comparison."""
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove accents and special characters
        text = re.sub(r'[àáâãäå]', 'a', text)
        text = re.sub(r'[èéêë]', 'e', text)
        text = re.sub(r'[ìíîï]', 'i', text)
        text = re.sub(r'[òóôõö]', 'o', text)
        text = re.sub(r'[ùúûü]', 'u', text)
        text = re.sub(r'[ç]', 'c', text)
        text = re.sub(r'[ñ]', 'n', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def _clean_text(self, text: str) -> str:
        """Internal method to clean raw text."""
        # Remove extra whitespace and newlines
        text = re.sub(r'\s+', ' ', text)
        
        # Remove non-printable characters
        text = re.sub(r'[^\x20-\x7E\u00A0-\uFFFF]', '', text)
        
        # Remove repeated punctuation
        text = re.sub(r'[.]{3,}', '...', text)
        text = re.sub(r'[-]{3,}', '---', text)
        
        return text.strip()


class PriceProcessor:
    """Processes and normalizes price information."""
    
    def __init__(self):
        self.logger = Logger()
        
        # Currency symbols and patterns
        self.currency_patterns = {
            Currency.EUR: [r'€', r'eur', r'euro'],
            Currency.USD: [r'\$', r'usd', r'dollar'],
            Currency.GBP: [r'£', r'gbp', r'pound']
        }
        
        # Dutch price patterns
        self.dutch_price_patterns = [
            r'€\s*(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?)',  # €123.45 or €1.234,56
            r'(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?)\s*€',  # 123.45€
            r'(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?)\s*euro',  # 123.45 euro
            r'prijs:?\s*€?\s*(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?)',  # prijs: €123.45
        ]
    
    def extract_price(self, text: str) -> Optional[PriceInfo]:
        """Extract price information from text."""
        if not text:
            return None
        
        try:
            # Clean the text
            clean_text = text.strip()
            
            # Try Dutch price patterns
            for pattern in self.dutch_price_patterns:
                match = re.search(pattern, clean_text, re.IGNORECASE)
                if match:
                    price_str = match.group(1) if match.groups() else match.group(0)
                    amount = self._parse_price_amount(price_str)
                    
                    if amount:
                        currency = self._detect_currency(clean_text)
                        
                        return PriceInfo(
                            amount=amount,
                            currency=currency,
                            original_text=clean_text,
                            is_sale=self._is_sale_price(clean_text)
                        )
            
            # Fallback: look for any number that might be a price
            number_match = re.search(r'(\d{1,6}(?:[.,]\d{2})?)', clean_text)
            if number_match:
                amount = self._parse_price_amount(number_match.group(1))
                if amount and amount > 0.01:  # Reasonable price threshold
                    return PriceInfo(
                        amount=amount,
                        currency=Currency.EUR,  # Default to EUR for Dutch sites
                        original_text=clean_text
                    )
            
            return None
            
        except Exception as e:
            self.logger.error("Price extraction failed", text=text, error=str(e))
            return None
    
    def normalize_price(self, price_info: PriceInfo) -> PriceInfo:
        """Normalize price information."""
        if not price_info:
            return price_info
        
        # Round to 2 decimal places
        if price_info.amount:
            price_info.amount = round(price_info.amount, 2)
        
        # Validate price range (reasonable for e-commerce)
        if price_info.amount and (price_info.amount < 0.01 or price_info.amount > 100000):
            self.logger.warning("Price outside reasonable range", amount=price_info.amount)
        
        return price_info
    
    def _parse_price_amount(self, price_str: str) -> Optional[float]:
        """Parse price string to float amount."""
        if not price_str:
            return None
        
        try:
            # Remove currency symbols
            clean_price = re.sub(r'[€$£]', '', price_str)
            
            # Handle Dutch number format (1.234,56)
            if ',' in clean_price and '.' in clean_price:
                # Check if comma is decimal separator
                if clean_price.rfind(',') > clean_price.rfind('.'):
                    # Dutch format: 1.234,56
                    clean_price = clean_price.replace('.', '').replace(',', '.')
                else:
                    # US format: 1,234.56
                    clean_price = clean_price.replace(',', '')
            elif ',' in clean_price:
                # Could be decimal separator or thousands separator
                parts = clean_price.split(',')
                if len(parts) == 2 and len(parts[1]) == 2:
                    # Likely decimal separator: 123,45
                    clean_price = clean_price.replace(',', '.')
                else:
                    # Likely thousands separator: 1,234
                    clean_price = clean_price.replace(',', '')
            
            # Convert to float
            amount = float(clean_price)
            return amount if amount > 0 else None
            
        except (ValueError, TypeError):
            return None
    
    def _detect_currency(self, text: str) -> Currency:
        """Detect currency from text."""
        text_lower = text.lower()
        
        for currency, patterns in self.currency_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    return currency
        
        # Default to EUR for Dutch sites
        return Currency.EUR
    
    def _is_sale_price(self, text: str) -> bool:
        """Check if price appears to be a sale price."""
        sale_indicators = [
            'sale', 'korting', 'aanbieding', 'actie', 'reduced',
            'was', 'nu', 'van', 'voor', 'special', 'discount'
        ]
        
        text_lower = text.lower()
        return any(indicator in text_lower for indicator in sale_indicators)
