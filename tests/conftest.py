"""Pytest configuration and fixtures."""

import asyncio
import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

from mcp_scraper.utils.config import Config
from mcp_scraper.ai.models import ProductData, ScrapingJob, JobStatus
from mcp_scraper.services.orchestrator import ScrapingOrchestrator


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    temp_dir = tempfile.mkdtemp()
    yield Path(temp_dir)
    shutil.rmtree(temp_dir)


@pytest.fixture
def test_config(temp_dir):
    """Create test configuration."""
    config = Config()
    config.export_dir = str(temp_dir / "exports")
    config.log_dir = str(temp_dir / "logs")
    config.data_dir = str(temp_dir / "data")
    config.max_concurrent_jobs = 2
    config.scraping_timeout = 30
    config.enable_ai_extraction = False  # Disable AI for faster tests
    return config


@pytest.fixture
def sample_product_data():
    """Create sample product data for testing."""
    return ProductData(
        name="Test Product",
        price=29.99,
        currency="EUR",
        url="https://example.com/product/1",
        image_url="https://example.com/image.jpg",
        description="A test product description",
        brand="Test Brand",
        category="Electronics",
        availability="In Stock",
        sku="TEST-001",
        confidence_score=0.95
    )


@pytest.fixture
def sample_scraping_job():
    """Create sample scraping job for testing."""
    return ScrapingJob(
        url="https://example-shop.nl/products",
        max_products=10,
        export_format="csv",
        status=JobStatus.PENDING
    )


@pytest.fixture
def mock_browser():
    """Create mock browser for testing."""
    mock_browser = AsyncMock()
    mock_page = AsyncMock()
    mock_browser.new_page.return_value = mock_page
    return mock_browser, mock_page


@pytest.fixture
def mock_llm():
    """Create mock LLM for testing."""
    mock_llm = AsyncMock()
    mock_llm.ainvoke.return_value = MagicMock(content="Mocked AI response")
    return mock_llm


@pytest.fixture
async def orchestrator(test_config):
    """Create orchestrator instance for testing."""
    # Mock the config
    import mcp_scraper.utils.config as config_module
    original_config = config_module.config
    config_module.config = test_config
    
    orchestrator = ScrapingOrchestrator()
    await orchestrator.initialize()
    
    yield orchestrator
    
    await orchestrator.cleanup()
    config_module.config = original_config


@pytest.fixture
def dutch_test_urls():
    """Dutch e-commerce URLs for testing."""
    return [
        "https://www.bol.com/nl/s/?searchtext=laptop",
        "https://www.coolblue.nl/laptops",
        "https://www.mediamarkt.nl/nl/category/_laptops-482723.html",
        "https://www.wehkamp.nl/dames/kleding/",
        "https://www.zalando.nl/dames-schoenen/"
    ]


@pytest.fixture
def mock_html_content():
    """Mock HTML content for testing."""
    return """
    <html>
    <head><title>Test Shop</title></head>
    <body>
        <div class="product">
            <h2 class="product-name">Test Laptop</h2>
            <span class="price">€899.99</span>
            <img src="/laptop.jpg" alt="Laptop">
            <p class="description">High-performance laptop</p>
            <span class="brand">TechBrand</span>
            <span class="category">Electronics</span>
            <span class="availability">Op voorraad</span>
            <span class="sku">LAPTOP-001</span>
        </div>
        <div class="product">
            <h2 class="product-name">Gaming Mouse</h2>
            <span class="price">€49.99</span>
            <img src="/mouse.jpg" alt="Mouse">
            <p class="description">RGB gaming mouse</p>
            <span class="brand">GameGear</span>
            <span class="category">Accessories</span>
            <span class="availability">Beperkte voorraad</span>
            <span class="sku">MOUSE-001</span>
        </div>
    </body>
    </html>
    """


@pytest.fixture
def mock_requests():
    """Mock requests for HTTP testing."""
    import requests
    from unittest.mock import patch
    
    with patch('requests.get') as mock_get:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {'content-type': 'text/html'}
        mock_response.text = """
        <html>
        <head><title>Test Page</title></head>
        <body><h1>Test Content</h1></body>
        </html>
        """
        mock_get.return_value = mock_response
        yield mock_get


# Test data constants
TEST_URLS = {
    "valid": [
        "https://example-shop.nl/products",
        "https://test-store.com/items",
        "https://shop.example.org/catalog"
    ],
    "invalid": [
        "not-a-url",
        "ftp://example.com",
        "https://",
        ""
    ],
    "dutch": [
        "https://www.bol.com/nl/",
        "https://www.coolblue.nl/",
        "https://www.mediamarkt.nl/",
        "https://www.wehkamp.nl/",
        "https://www.zalando.nl/"
    ]
}

EXPECTED_PLATFORMS = {
    "https://shop.shopify.com/": "shopify",
    "https://example.com/wp-content/": "woocommerce",
    "https://magento-store.com/": "magento",
    "https://prestashop-site.com/": "prestashop",
    "https://opencart-shop.com/": "opencart"
}
