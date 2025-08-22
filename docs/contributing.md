# Contributing Guide

Thank you for your interest in contributing to the MCP E-commerce Scraper! This guide will help you get started with contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contributing Process](#contributing-process)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Documentation](#documentation)
- [Pull Request Process](#pull-request-process)

## Code of Conduct

This project adheres to a code of conduct that we expect all contributors to follow:

- **Be respectful**: Treat everyone with respect and kindness
- **Be inclusive**: Welcome newcomers and help them learn
- **Be collaborative**: Work together to improve the project
- **Be constructive**: Provide helpful feedback and suggestions

## Getting Started

### Prerequisites

- Python 3.11 or higher
- Git
- Basic understanding of web scraping concepts
- Familiarity with async/await programming

### Areas for Contribution

We welcome contributions in the following areas:

1. **Core Features**
   - New e-commerce platform support
   - Enhanced AI extraction capabilities
   - Performance optimizations
   - Security improvements

2. **Documentation**
   - API documentation improvements
   - Tutorial creation
   - Code examples
   - Translation to other languages

3. **Testing**
   - Unit test coverage
   - Integration tests
   - Performance tests
   - E-commerce site validation

4. **Infrastructure**
   - Docker improvements
   - CI/CD enhancements
   - Monitoring and logging
   - Deployment scripts

## Development Setup

### 1. Fork and Clone

```bash
# Fork the repository on GitHub
# Then clone your fork
git clone https://github.com/your-username/MCP-scraper.git
cd MCP-scraper
```

### 2. Set Up Development Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -r client/requirements.txt
pip install -r tests/requirements.txt

# Install development dependencies
pip install -e .
```

### 3. Install Pre-commit Hooks

```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install
```

### 4. Set Up Configuration

```bash
# Copy environment template
cp .env.example .env.development

# Edit configuration for development
nano .env.development
```

### 5. Verify Setup

```bash
# Run tests
python tests/run_tests.py all

# Start development server
python run_server.py --verbose
```

## Contributing Process

### 1. Choose an Issue

- Browse [open issues](https://github.com/project/issues)
- Look for issues labeled `good first issue` for beginners
- Comment on the issue to indicate you're working on it

### 2. Create a Branch

```bash
# Create and switch to a new branch
git checkout -b feature/your-feature-name

# Or for bug fixes
git checkout -b fix/bug-description
```

### 3. Make Changes

- Write clean, well-documented code
- Follow the coding standards (see below)
- Add tests for new functionality
- Update documentation as needed

### 4. Test Your Changes

```bash
# Run all tests
python tests/run_tests.py all --coverage

# Run specific test categories
python tests/run_tests.py unit
python tests/run_tests.py integration

# Test with real e-commerce sites
python tests/run_tests.py dutch
```

### 5. Commit Changes

```bash
# Stage changes
git add .

# Commit with descriptive message
git commit -m "feat: add support for new e-commerce platform"

# Or for bug fixes
git commit -m "fix: resolve memory leak in browser pool"
```

### 6. Push and Create Pull Request

```bash
# Push to your fork
git push origin feature/your-feature-name

# Create pull request on GitHub
```

## Coding Standards

### Python Style Guide

We follow PEP 8 with some modifications:

- **Line Length**: 88 characters (Black formatter default)
- **Imports**: Use absolute imports, group by standard/third-party/local
- **Type Hints**: Use type hints for all public functions
- **Docstrings**: Use Google-style docstrings

### Code Formatting

We use automated code formatting:

```bash
# Format code with Black
black mcp_scraper/ tests/ client/

# Sort imports with isort
isort mcp_scraper/ tests/ client/

# Check with flake8
flake8 mcp_scraper/ tests/ client/
```

### Example Code Style

```python
from typing import Optional, List, Dict, Any
import asyncio
from pathlib import Path

from pydantic import BaseModel, Field
from structlog import get_logger

logger = get_logger(__name__)


class ProductData(BaseModel):
    """Product data model with validation.
    
    Attributes:
        name: Product name
        price: Product price in cents
        currency: Currency code (ISO 4217)
        description: Product description
    """
    
    name: str = Field(..., min_length=1, max_length=500)
    price: int = Field(..., ge=0)
    currency: str = Field(..., regex=r'^[A-Z]{3}$')
    description: Optional[str] = Field(None, max_length=5000)


async def extract_product_data(
    html_content: str,
    platform: str,
    use_ai: bool = True
) -> List[ProductData]:
    """Extract product data from HTML content.
    
    Args:
        html_content: Raw HTML content to parse
        platform: E-commerce platform identifier
        use_ai: Whether to use AI-powered extraction
        
    Returns:
        List of extracted product data
        
    Raises:
        ExtractionError: If extraction fails
    """
    logger.info("Starting product extraction", platform=platform, use_ai=use_ai)
    
    try:
        # Implementation here
        products = []
        return products
    except Exception as e:
        logger.error("Product extraction failed", error=str(e))
        raise ExtractionError(f"Failed to extract products: {e}") from e
```

### Naming Conventions

- **Classes**: PascalCase (`ProductExtractor`)
- **Functions/Variables**: snake_case (`extract_products`)
- **Constants**: UPPER_SNAKE_CASE (`MAX_PRODUCTS`)
- **Private Members**: Leading underscore (`_internal_method`)

## Testing Guidelines

### Test Structure

```
tests/
├── unit/                 # Unit tests
│   ├── test_services/
│   ├── test_utils/
│   └── test_models/
├── integration/          # Integration tests
│   ├── test_workflows/
│   └── test_api/
├── e2e/                 # End-to-end tests
│   └── test_scraping/
└── fixtures/            # Test data and fixtures
```

### Writing Tests

```python
import pytest
import asyncio
from unittest.mock import Mock, AsyncMock

from mcp_scraper.services.scraper import WebScraper
from mcp_scraper.models.job import ScrapingJob


class TestWebScraper:
    """Test suite for WebScraper class."""
    
    @pytest.fixture
    async def scraper(self):
        """Create a WebScraper instance for testing."""
        scraper = WebScraper()
        await scraper.initialize()
        yield scraper
        await scraper.cleanup()
    
    @pytest.fixture
    def sample_job(self):
        """Create a sample scraping job."""
        return ScrapingJob(
            url="https://test-shop.com/products",
            max_products=10,
            export_format="csv"
        )
    
    @pytest.mark.asyncio
    async def test_scrape_products_success(self, scraper, sample_job):
        """Test successful product scraping."""
        # Arrange
        expected_products = 5
        
        # Act
        result = await scraper.scrape_products(sample_job)
        
        # Assert
        assert result.success is True
        assert len(result.products) == expected_products
        assert all(product.name for product in result.products)
    
    @pytest.mark.asyncio
    async def test_scrape_products_invalid_url(self, scraper):
        """Test scraping with invalid URL."""
        # Arrange
        invalid_job = ScrapingJob(
            url="invalid-url",
            max_products=10,
            export_format="csv"
        )
        
        # Act & Assert
        with pytest.raises(ValidationError):
            await scraper.scrape_products(invalid_job)
```

### Test Categories

1. **Unit Tests**: Test individual functions and classes
2. **Integration Tests**: Test service interactions
3. **End-to-End Tests**: Test complete workflows
4. **Performance Tests**: Test performance characteristics

### Running Tests

```bash
# Run all tests
python tests/run_tests.py all

# Run with coverage
python tests/run_tests.py all --coverage

# Run specific category
python tests/run_tests.py unit

# Run specific test file
pytest tests/unit/test_scraper.py -v

# Run with debugging
pytest tests/unit/test_scraper.py -v -s --pdb
```

## Documentation

### Documentation Types

1. **API Documentation**: Function and class documentation
2. **User Guides**: How-to guides for users
3. **Developer Guides**: Technical documentation for developers
4. **Examples**: Code examples and tutorials

### Writing Documentation

- Use clear, concise language
- Include code examples
- Add diagrams where helpful
- Keep documentation up-to-date with code changes

### Documentation Format

We use Markdown for documentation with the following structure:

```markdown
# Title

Brief description of the topic.

## Section 1

Content with examples:

```python
# Code example
def example_function():
    return "Hello, World!"
```

### Subsection

More detailed information.

## See Also

- [Related Topic](link)
- [Another Topic](link)
```

## Pull Request Process

### Before Submitting

1. **Test Your Changes**: Ensure all tests pass
2. **Update Documentation**: Update relevant documentation
3. **Check Code Style**: Run linting and formatting tools
4. **Write Good Commit Messages**: Use conventional commit format

### Pull Request Template

```markdown
## Description

Brief description of changes made.

## Type of Change

- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Testing

- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist

- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
```

### Review Process

1. **Automated Checks**: CI/CD pipeline runs tests and checks
2. **Code Review**: Maintainers review the code
3. **Feedback**: Address any feedback or requested changes
4. **Approval**: Once approved, the PR will be merged

### Commit Message Format

We use conventional commits:

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test changes
- `chore`: Maintenance tasks

Examples:
```
feat(scraper): add support for Magento platform
fix(ai): resolve memory leak in extraction service
docs(api): update API documentation with new endpoints
```

## Getting Help

### Communication Channels

- **GitHub Issues**: For bug reports and feature requests
- **GitHub Discussions**: For questions and general discussion
- **Email**: [maintainer-email] for private matters

### Resources

- [Architecture Guide](architecture.md)
- [API Documentation](api.md)
- [Configuration Guide](configuration.md)
- [Testing Guide](../tests/README.md)

## Recognition

Contributors will be recognized in:

- **CONTRIBUTORS.md**: List of all contributors
- **Release Notes**: Major contributions mentioned in releases
- **GitHub**: Contributor statistics and badges

Thank you for contributing to the MCP E-commerce Scraper! 🎉
