# MCP Scraper Test Suite

Comprehensive test suite for the MCP Scraper project, including unit tests, integration tests, and validation against Dutch e-commerce sites.

## Test Structure

```
tests/
├── __init__.py                 # Test package initialization
├── conftest.py                 # Pytest configuration and fixtures
├── test_url_validation.py      # URL validation service tests
├── test_platform_detection.py  # Platform detection service tests
├── test_scraping_service.py    # Web scraping service tests
├── test_integration.py         # End-to-end integration tests
├── run_tests.py               # Test runner script
├── requirements.txt           # Testing dependencies
└── README.md                  # This file
```

## Installation

Install testing dependencies:

```bash
pip install -r tests/requirements.txt
```

Install the main package in development mode:

```bash
pip install -e .
```

## Running Tests

### Quick Start

```bash
# Check test environment
python tests/run_tests.py check

# Run all tests
python tests/run_tests.py all

# Run with coverage
python tests/run_tests.py all --coverage --verbose
```

### Test Categories

#### Unit Tests
Test individual components in isolation:

```bash
# Run all unit tests
python tests/run_tests.py unit

# Run with coverage
python tests/run_tests.py unit --coverage

# Run specific test file
python tests/run_tests.py test tests/test_url_validation.py

# Run specific test function
python tests/run_tests.py test tests/test_url_validation.py::TestURLValidator::test_valid_urls
```

#### Integration Tests
Test complete workflows and component interactions:

```bash
# Run integration tests
python tests/run_tests.py integration

# Run with verbose output
python tests/run_tests.py integration --verbose
```

#### Dutch E-commerce Validation
Validate functionality against Dutch e-commerce patterns:

```bash
# Run Dutch site validation
python tests/run_tests.py dutch
```

### Test Reports

Generate comprehensive test reports:

```bash
# Generate HTML report with coverage
python tests/run_tests.py report
```

This creates:
- `tests/report.html` - Test execution report
- `tests/coverage_html/index.html` - Coverage report
- `tests/coverage.xml` - Coverage data for CI/CD

## Test Coverage

### Current Test Coverage

The test suite covers:

- **URL Validation Service** (95%+)
  - Valid/invalid URL formats
  - HTTP response validation
  - Content type checking
  - Error handling (timeouts, SSL errors)
  - Dutch e-commerce site compatibility

- **Platform Detection Service** (90%+)
  - Shopify, WooCommerce, Magento detection
  - PrestaShop, OpenCart identification
  - Dutch language pattern recognition
  - Currency detection (EUR, USD, GBP)
  - Platform-specific feature extraction

- **Scraping Service** (85%+)
  - Product data extraction
  - Price parsing (multiple formats)
  - Dutch text processing
  - Pagination handling
  - Infinite scroll detection
  - Anti-bot measures
  - Error recovery

- **Integration Tests** (80%+)
  - End-to-end scraping workflows
  - Concurrent job processing
  - Export functionality (CSV/Excel)
  - Metrics collection
  - Job cancellation
  - Error recovery

### Coverage Goals

- **Unit Tests**: 95%+ line coverage
- **Integration Tests**: 80%+ workflow coverage
- **Dutch Sites**: 100% compatibility validation

## Test Data and Fixtures

### Fixtures Available

- `test_config` - Test configuration with temporary directories
- `sample_product_data` - Sample ProductData instance
- `sample_scraping_job` - Sample ScrapingJob instance
- `mock_browser` - Mock Playwright browser
- `mock_llm` - Mock LLM for AI extraction
- `orchestrator` - Configured orchestrator instance
- `dutch_test_urls` - List of Dutch e-commerce URLs
- `mock_html_content` - Sample HTML with product data

### Test Data Constants

- `TEST_URLS` - Valid/invalid URL examples
- `EXPECTED_PLATFORMS` - Platform detection test cases
- Dutch e-commerce patterns and expected results

## Writing New Tests

### Test File Structure

```python
"""Tests for [component name]."""

import pytest
from unittest.mock import patch, AsyncMock

from mcp_scraper.services.[component] import [ComponentClass]


class Test[ComponentClass]:
    """Test [component] functionality."""
    
    @pytest.fixture
    async def component(self):
        """Create component instance."""
        return [ComponentClass]()
    
    @pytest.mark.asyncio
    async def test_[functionality](self, component):
        """Test [specific functionality]."""
        # Test implementation
        pass
```

### Best Practices

1. **Use descriptive test names** that explain what is being tested
2. **Mock external dependencies** (HTTP requests, file system, etc.)
3. **Test both success and failure cases**
4. **Use fixtures for common setup**
5. **Keep tests independent** - no shared state
6. **Test edge cases** and error conditions
7. **Use async/await** for async functions
8. **Add docstrings** explaining test purpose

### Adding Dutch E-commerce Tests

When adding tests for Dutch sites:

1. Use Dutch text patterns in test data
2. Test EUR currency handling
3. Validate Dutch availability terms ("Op voorraad", "Uitverkocht")
4. Test Dutch product categories and descriptions
5. Ensure proper encoding handling (UTF-8)

Example:
```python
def test_dutch_product_extraction(self, scraper):
    """Test extraction of Dutch product data."""
    dutch_html = """
    <div class="product">
        <h2>Nederlandse Laptop</h2>
        <span class="prijs">€1.299,99</span>
        <span class="voorraad">Op voorraad</span>
    </div>
    """
    
    products = scraper.extract_products(dutch_html)
    assert products[0].name == "Nederlandse Laptop"
    assert products[0].price == 1299.99
    assert products[0].currency == "EUR"
```

## Continuous Integration

### GitHub Actions

The test suite is designed to work with CI/CD pipelines:

```yaml
# .github/workflows/tests.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt -r tests/requirements.txt
      - run: python tests/run_tests.py all --coverage
      - uses: codecov/codecov-action@v3
        with:
          file: tests/coverage.xml
```

### Local Pre-commit Hooks

Set up pre-commit testing:

```bash
# Install pre-commit
pip install pre-commit

# Set up hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

## Troubleshooting

### Common Issues

#### Import Errors
```bash
# Ensure package is installed in development mode
pip install -e .

# Check Python path
python -c "import sys; print(sys.path)"
```

#### Async Test Issues
```bash
# Ensure pytest-asyncio is installed
pip install pytest-asyncio

# Check for proper async test marking
@pytest.mark.asyncio
async def test_async_function():
    pass
```

#### Mock Issues
```bash
# Use proper async mocks for async functions
mock_func = AsyncMock()
mock_func.return_value = expected_result
```

#### Browser Tests
```bash
# Install Playwright browsers for integration tests
playwright install chromium
```

### Performance Issues

If tests are slow:

1. **Use mocks** instead of real HTTP requests
2. **Reduce test data size** 
3. **Run tests in parallel**: `pytest -n auto`
4. **Skip slow tests** during development: `pytest -m "not slow"`

### Debugging Tests

```bash
# Run with verbose output
python tests/run_tests.py all --verbose

# Run single test with debugging
python -m pytest tests/test_file.py::test_function -v -s

# Use pdb for debugging
python -m pytest tests/test_file.py::test_function --pdb
```

## Contributing

When contributing tests:

1. **Add tests for new features**
2. **Maintain or improve coverage**
3. **Test Dutch e-commerce compatibility**
4. **Update documentation**
5. **Follow existing patterns**
6. **Run full test suite before submitting**

### Test Review Checklist

- [ ] Tests cover new functionality
- [ ] Tests include error cases
- [ ] Dutch e-commerce patterns tested
- [ ] Mocks used appropriately
- [ ] Tests are independent
- [ ] Documentation updated
- [ ] All tests pass locally
