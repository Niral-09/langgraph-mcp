"""Tests for URL validation service."""

import pytest
from unittest.mock import patch, AsyncMock

from mcp_scraper.services.url_validation import URLValidator
from tests.conftest import TEST_URLS


class TestURLValidator:
    """Test URL validation functionality."""
    
    @pytest.fixture
    async def validator(self):
        """Create URL validator instance."""
        return URLValidator()
    
    @pytest.mark.asyncio
    async def test_valid_urls(self, validator):
        """Test validation of valid URLs."""
        for url in TEST_URLS["valid"]:
            with patch('aiohttp.ClientSession.get') as mock_get:
                mock_response = AsyncMock()
                mock_response.status = 200
                mock_response.headers = {'content-type': 'text/html'}
                mock_get.return_value.__aenter__.return_value = mock_response
                
                result = await validator.validate_url(url)
                assert result is True, f"URL should be valid: {url}"
    
    @pytest.mark.asyncio
    async def test_invalid_urls(self, validator):
        """Test validation of invalid URLs."""
        for url in TEST_URLS["invalid"]:
            result = await validator.validate_url(url)
            assert result is False, f"URL should be invalid: {url}"
    
    @pytest.mark.asyncio
    async def test_unreachable_urls(self, validator):
        """Test validation of unreachable URLs."""
        with patch('aiohttp.ClientSession.get') as mock_get:
            mock_get.side_effect = Exception("Connection failed")
            
            result = await validator.validate_url("https://unreachable-site.com")
            assert result is False
    
    @pytest.mark.asyncio
    async def test_non_html_content(self, validator):
        """Test validation of non-HTML content."""
        with patch('aiohttp.ClientSession.get') as mock_get:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.headers = {'content-type': 'application/json'}
            mock_get.return_value.__aenter__.return_value = mock_response
            
            result = await validator.validate_url("https://api.example.com/data.json")
            assert result is False
    
    @pytest.mark.asyncio
    async def test_http_error_codes(self, validator):
        """Test validation with HTTP error codes."""
        error_codes = [404, 403, 500, 503]
        
        for code in error_codes:
            with patch('aiohttp.ClientSession.get') as mock_get:
                mock_response = AsyncMock()
                mock_response.status = code
                mock_get.return_value.__aenter__.return_value = mock_response
                
                result = await validator.validate_url("https://example.com")
                assert result is False, f"Should reject HTTP {code}"
    
    @pytest.mark.asyncio
    async def test_redirects(self, validator):
        """Test validation with redirects."""
        with patch('aiohttp.ClientSession.get') as mock_get:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.headers = {'content-type': 'text/html'}
            mock_response.url = "https://final-destination.com"
            mock_get.return_value.__aenter__.return_value = mock_response
            
            result = await validator.validate_url("https://redirect-source.com")
            assert result is True
    
    @pytest.mark.asyncio
    async def test_dutch_ecommerce_sites(self, validator):
        """Test validation of Dutch e-commerce sites."""
        # Mock successful responses for Dutch sites
        with patch('aiohttp.ClientSession.get') as mock_get:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.headers = {'content-type': 'text/html; charset=utf-8'}
            mock_get.return_value.__aenter__.return_value = mock_response
            
            for url in TEST_URLS["dutch"]:
                result = await validator.validate_url(url)
                assert result is True, f"Dutch site should be valid: {url}"
    
    @pytest.mark.asyncio
    async def test_timeout_handling(self, validator):
        """Test handling of request timeouts."""
        import asyncio
        
        with patch('aiohttp.ClientSession.get') as mock_get:
            mock_get.side_effect = asyncio.TimeoutError("Request timeout")
            
            result = await validator.validate_url("https://slow-site.com")
            assert result is False
    
    @pytest.mark.asyncio
    async def test_ssl_errors(self, validator):
        """Test handling of SSL errors."""
        import ssl
        
        with patch('aiohttp.ClientSession.get') as mock_get:
            mock_get.side_effect = ssl.SSLError("SSL verification failed")
            
            result = await validator.validate_url("https://bad-ssl.com")
            assert result is False
    
    def test_url_format_validation(self, validator):
        """Test URL format validation."""
        # Test various URL formats
        test_cases = [
            ("https://example.com", True),
            ("http://example.com", True),
            ("https://sub.example.com/path", True),
            ("https://example.com:8080/path", True),
            ("ftp://example.com", False),
            ("mailto:test@example.com", False),
            ("javascript:alert('xss')", False),
            ("data:text/html,<script>alert('xss')</script>", False),
            ("", False),
            ("not-a-url", False),
            ("https://", False),
            ("https:///path", False)
        ]
        
        for url, expected in test_cases:
            result = validator._is_valid_url_format(url)
            assert result == expected, f"URL format validation failed for: {url}"
    
    def test_content_type_validation(self, validator):
        """Test content type validation."""
        test_cases = [
            ("text/html", True),
            ("text/html; charset=utf-8", True),
            ("application/xhtml+xml", True),
            ("application/json", False),
            ("text/plain", False),
            ("image/jpeg", False),
            ("application/pdf", False),
            ("", False),
            (None, False)
        ]
        
        for content_type, expected in test_cases:
            result = validator._is_html_content(content_type)
            assert result == expected, f"Content type validation failed for: {content_type}"
