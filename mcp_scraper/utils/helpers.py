"""Helper utility functions."""

import re
import unicodedata
from typing import Optional
from decimal import Decimal, InvalidOperation


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename by removing or replacing invalid characters.
    
    Args:
        filename: The filename to sanitize
        
    Returns:
        A sanitized filename safe for filesystem use
    """
    # Remove or replace invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove control characters
    filename = ''.join(char for char in filename if ord(char) >= 32)
    
    # Normalize unicode characters
    filename = unicodedata.normalize('NFKD', filename)
    
    # Limit length
    if len(filename) > 255:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        max_name_len = 255 - len(ext) - 1 if ext else 255
        filename = name[:max_name_len] + ('.' + ext if ext else '')
    
    # Ensure it's not empty
    if not filename.strip():
        filename = 'untitled'
    
    return filename.strip()


def normalize_price(price_str: str) -> Optional[Decimal]:
    """
    Normalize a price string to a Decimal value.
    
    Args:
        price_str: The price string to normalize
        
    Returns:
        Decimal value or None if parsing fails
    """
    if not price_str:
        return None
    
    # Remove common currency symbols and whitespace
    price_str = re.sub(r'[€$£¥₹₽¢₩₪₦₨₱₡₵₴₸₼₾₿]', '', price_str)
    price_str = price_str.strip()
    
    # Handle common European format (comma as decimal separator)
    if ',' in price_str and '.' in price_str:
        # Format like 1.234,56 (European)
        if price_str.rfind(',') > price_str.rfind('.'):
            price_str = price_str.replace('.', '').replace(',', '.')
        # Format like 1,234.56 (US)
        else:
            price_str = price_str.replace(',', '')
    elif ',' in price_str:
        # Check if comma is likely decimal separator
        parts = price_str.split(',')
        if len(parts) == 2 and len(parts[1]) <= 2:
            price_str = price_str.replace(',', '.')
        else:
            price_str = price_str.replace(',', '')
    
    # Extract numeric value
    price_match = re.search(r'(\d+(?:\.\d{1,2})?)', price_str)
    if not price_match:
        return None
    
    try:
        return Decimal(price_match.group(1))
    except InvalidOperation:
        return None


def detect_language(text: str) -> str:
    """
    Detect the language of a text string.
    
    Args:
        text: The text to analyze
        
    Returns:
        Language code (e.g., 'en', 'nl', 'de')
    """
    if not text:
        return 'en'
    
    # Simple heuristic-based language detection
    text_lower = text.lower()
    
    # Dutch indicators
    dutch_words = ['de', 'het', 'een', 'van', 'en', 'in', 'op', 'met', 'voor', 'aan', 'bij', 'door', 'over', 'onder', 'tussen']
    dutch_count = sum(1 for word in dutch_words if word in text_lower)
    
    # German indicators
    german_words = ['der', 'die', 'das', 'und', 'in', 'von', 'zu', 'mit', 'auf', 'für', 'an', 'bei', 'durch', 'über', 'unter']
    german_count = sum(1 for word in german_words if word in text_lower)
    
    # French indicators
    french_words = ['le', 'la', 'les', 'de', 'et', 'à', 'un', 'une', 'dans', 'pour', 'avec', 'sur', 'par', 'sous', 'entre']
    french_count = sum(1 for word in french_words if word in text_lower)
    
    # Spanish indicators
    spanish_words = ['el', 'la', 'los', 'las', 'de', 'y', 'a', 'en', 'un', 'una', 'con', 'por', 'para', 'sobre', 'entre']
    spanish_count = sum(1 for word in spanish_words if word in text_lower)
    
    # Determine language based on highest count
    counts = {
        'nl': dutch_count,
        'de': german_count,
        'fr': french_count,
        'es': spanish_count
    }
    
    max_lang = max(counts, key=counts.get)
    if counts[max_lang] > 2:  # Minimum threshold
        return max_lang
    
    return 'en'  # Default to English


def extract_numbers(text: str) -> list[str]:
    """
    Extract all numbers from a text string.
    
    Args:
        text: The text to extract numbers from
        
    Returns:
        List of number strings found in the text
    """
    return re.findall(r'\d+(?:[.,]\d+)*', text)


def clean_text(text: str) -> str:
    """
    Clean and normalize text by removing extra whitespace and special characters.
    
    Args:
        text: The text to clean
        
    Returns:
        Cleaned text
    """
    if not text:
        return ''
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove control characters except newlines and tabs
    text = ''.join(char for char in text if ord(char) >= 32 or char in '\n\t')
    
    # Strip leading/trailing whitespace
    return text.strip()


def truncate_text(text: str, max_length: int = 100, suffix: str = '...') -> str:
    """
    Truncate text to a maximum length with optional suffix.
    
    Args:
        text: The text to truncate
        max_length: Maximum length of the result
        suffix: Suffix to add if text is truncated
        
    Returns:
        Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    if len(suffix) >= max_length:
        return text[:max_length]
    
    return text[:max_length - len(suffix)] + suffix


def format_currency(amount: Decimal, currency: str = 'EUR') -> str:
    """
    Format a decimal amount as currency.
    
    Args:
        amount: The amount to format
        currency: Currency code (EUR, USD, etc.)
        
    Returns:
        Formatted currency string
    """
    if currency.upper() == 'EUR':
        return f"€{amount:.2f}"
    elif currency.upper() == 'USD':
        return f"${amount:.2f}"
    elif currency.upper() == 'GBP':
        return f"£{amount:.2f}"
    else:
        return f"{amount:.2f} {currency}"


def is_valid_ean(ean: str) -> bool:
    """
    Validate an EAN (European Article Number) barcode.
    
    Args:
        ean: The EAN string to validate
        
    Returns:
        True if valid EAN, False otherwise
    """
    if not ean or not ean.isdigit():
        return False
    
    if len(ean) not in [8, 13]:
        return False
    
    # Calculate checksum
    checksum = 0
    for i, digit in enumerate(ean[:-1]):
        weight = 3 if i % 2 == 1 else 1
        checksum += int(digit) * weight
    
    check_digit = (10 - (checksum % 10)) % 10
    return check_digit == int(ean[-1])
