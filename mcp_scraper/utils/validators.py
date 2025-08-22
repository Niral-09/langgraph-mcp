"""Validation utility functions."""

import re
from urllib.parse import urlparse
from typing import Optional


def validate_url(url: str) -> bool:
    """
    Validate if a string is a valid URL.
    
    Args:
        url: The URL string to validate
        
    Returns:
        True if valid URL, False otherwise
    """
    if not url:
        return False
    
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def validate_email(email: str) -> bool:
    """
    Validate if a string is a valid email address.
    
    Args:
        email: The email string to validate
        
    Returns:
        True if valid email, False otherwise
    """
    if not email:
        return False
    
    # Basic email regex pattern
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_domain(domain: str) -> bool:
    """
    Validate if a string is a valid domain name.
    
    Args:
        domain: The domain string to validate
        
    Returns:
        True if valid domain, False otherwise
    """
    if not domain:
        return False
    
    # Domain regex pattern
    pattern = r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)*[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$'
    return re.match(pattern, domain) is not None and len(domain) <= 253


def validate_phone(phone: str) -> bool:
    """
    Validate if a string is a valid phone number.
    
    Args:
        phone: The phone string to validate
        
    Returns:
        True if valid phone number, False otherwise
    """
    if not phone:
        return False
    
    # Remove common phone number formatting
    cleaned = re.sub(r'[^\d+]', '', phone)
    
    # Basic phone number validation (international format)
    pattern = r'^\+?[1-9]\d{1,14}$'
    return re.match(pattern, cleaned) is not None


def validate_postal_code(postal_code: str, country: str = 'NL') -> bool:
    """
    Validate postal code for specific countries.
    
    Args:
        postal_code: The postal code to validate
        country: Country code (NL, US, DE, etc.)
        
    Returns:
        True if valid postal code for the country, False otherwise
    """
    if not postal_code:
        return False
    
    patterns = {
        'NL': r'^\d{4}\s?[A-Z]{2}$',  # Dutch postal code: 1234 AB
        'US': r'^\d{5}(-\d{4})?$',    # US ZIP code: 12345 or 12345-6789
        'DE': r'^\d{5}$',             # German postal code: 12345
        'GB': r'^[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}$',  # UK postal code
        'FR': r'^\d{5}$',             # French postal code: 12345
        'BE': r'^\d{4}$',             # Belgian postal code: 1234
    }
    
    pattern = patterns.get(country.upper())
    if not pattern:
        return True  # Unknown country, assume valid
    
    return re.match(pattern, postal_code.upper()) is not None


def validate_iban(iban: str) -> bool:
    """
    Validate International Bank Account Number (IBAN).
    
    Args:
        iban: The IBAN string to validate
        
    Returns:
        True if valid IBAN, False otherwise
    """
    if not iban:
        return False
    
    # Remove spaces and convert to uppercase
    iban = iban.replace(' ', '').upper()
    
    # Check length (15-34 characters)
    if len(iban) < 15 or len(iban) > 34:
        return False
    
    # Check format (2 letters + 2 digits + up to 30 alphanumeric)
    if not re.match(r'^[A-Z]{2}\d{2}[A-Z0-9]+$', iban):
        return False
    
    # Move first 4 characters to end
    rearranged = iban[4:] + iban[:4]
    
    # Replace letters with numbers (A=10, B=11, ..., Z=35)
    numeric = ''
    for char in rearranged:
        if char.isalpha():
            numeric += str(ord(char) - ord('A') + 10)
        else:
            numeric += char
    
    # Check mod 97
    try:
        return int(numeric) % 97 == 1
    except ValueError:
        return False


def validate_vat_number(vat: str, country: str = 'NL') -> bool:
    """
    Validate VAT number for specific countries.
    
    Args:
        vat: The VAT number to validate
        country: Country code
        
    Returns:
        True if valid VAT number format, False otherwise
    """
    if not vat:
        return False
    
    # Remove spaces and convert to uppercase
    vat = vat.replace(' ', '').upper()
    
    patterns = {
        'NL': r'^NL\d{9}B\d{2}$',     # Dutch VAT: NL123456789B01
        'DE': r'^DE\d{9}$',           # German VAT: DE123456789
        'FR': r'^FR[A-Z0-9]{2}\d{9}$', # French VAT: FR12345678901
        'BE': r'^BE0\d{9}$',          # Belgian VAT: BE0123456789
        'GB': r'^GB(\d{9}|\d{12})$',  # UK VAT: GB123456789 or GB123456789012
    }
    
    pattern = patterns.get(country.upper())
    if not pattern:
        return True  # Unknown country, assume valid
    
    return re.match(pattern, vat) is not None


def validate_product_code(code: str, code_type: str = 'EAN') -> bool:
    """
    Validate product codes (EAN, UPC, SKU, etc.).
    
    Args:
        code: The product code to validate
        code_type: Type of code (EAN, UPC, SKU)
        
    Returns:
        True if valid code format, False otherwise
    """
    if not code:
        return False
    
    if code_type.upper() == 'EAN':
        # EAN-8 or EAN-13
        return code.isdigit() and len(code) in [8, 13]
    elif code_type.upper() == 'UPC':
        # UPC-A (12 digits)
        return code.isdigit() and len(code) == 12
    elif code_type.upper() == 'SKU':
        # SKU can be alphanumeric, typically 8-20 characters
        return re.match(r'^[A-Z0-9-_]{3,20}$', code.upper()) is not None
    
    return True  # Unknown type, assume valid


def validate_price(price: str) -> bool:
    """
    Validate if a string represents a valid price.
    
    Args:
        price: The price string to validate
        
    Returns:
        True if valid price format, False otherwise
    """
    if not price:
        return False
    
    # Remove currency symbols and whitespace
    cleaned = re.sub(r'[€$£¥₹₽¢₩₪₦₨₱₡₵₴₸₼₾₿\s]', '', price)
    
    # Check for valid decimal number
    pattern = r'^\d+([.,]\d{1,2})?$'
    return re.match(pattern, cleaned) is not None


def validate_coordinates(lat: str, lon: str) -> bool:
    """
    Validate latitude and longitude coordinates.
    
    Args:
        lat: Latitude string
        lon: Longitude string
        
    Returns:
        True if valid coordinates, False otherwise
    """
    try:
        lat_float = float(lat)
        lon_float = float(lon)
        
        return -90 <= lat_float <= 90 and -180 <= lon_float <= 180
    except (ValueError, TypeError):
        return False


def validate_color_hex(color: str) -> bool:
    """
    Validate hexadecimal color code.
    
    Args:
        color: The color hex string to validate
        
    Returns:
        True if valid hex color, False otherwise
    """
    if not color:
        return False
    
    # Remove # if present
    color = color.lstrip('#')
    
    # Check for valid hex color (3 or 6 characters)
    pattern = r'^[A-Fa-f0-9]{3}$|^[A-Fa-f0-9]{6}$'
    return re.match(pattern, color) is not None


def validate_size(size: str) -> bool:
    """
    Validate clothing/product size.
    
    Args:
        size: The size string to validate
        
    Returns:
        True if valid size format, False otherwise
    """
    if not size:
        return False
    
    size = size.upper().strip()
    
    # Common size patterns
    patterns = [
        r'^(XXS|XS|S|M|L|XL|XXL|XXXL)$',  # Standard sizes
        r'^\d+$',                          # Numeric sizes
        r'^\d+[A-Z]?$',                   # Numeric with letter
        r'^\d+/\d+$',                     # Fraction sizes
        r'^\d+\.\d+$',                    # Decimal sizes
    ]
    
    return any(re.match(pattern, size) for pattern in patterns)
