# MCP E-commerce Scraper

A comprehensive Model Context Protocol (MCP) server for e-commerce scraping that dynamically extracts product listings and attributes from any e-commerce website URL, outputting structured data in Excel/CSV format.

## 🚀 Features

- **🌐 Universal E-commerce Scraping**: Works with any e-commerce website
- **🔌 MCP Protocol Integration**: Full Model Context Protocol server implementation
- **🤖 AI-Powered Extraction**: Uses LangChain and local LLM for intelligent attribute extraction
- **🇳🇱 Dutch Language Support**: Specialized support for Dutch e-commerce sites
- **📊 Multiple Export Formats**: CSV and Excel output with structured data
- **📈 Real-time Monitoring**: Job tracking and progress monitoring through MCP interfaces
- **⚡ Scalable Architecture**: Modular design with concurrent processing capabilities
- **🛡️ Anti-Bot Protection**: Advanced measures to bypass detection systems
- **🔄 Concurrent Processing**: Handle multiple scraping jobs simultaneously
- **📱 Web Dashboard**: Modern web interface for job management

## 🏗️ Architecture

The system follows a modular MCP-based microservices architecture:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   MCP Clients   │    │  Web Dashboard  │    │   CLI Client    │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                      │                      │
          └──────────────────────┼──────────────────────┘
                                 │
                    ┌─────────────▼───────────────┐
                    │       MCP Server Core       │
                    │   (Request Handling &       │
                    │    Resource Management)     │
                    └─────────────┬───────────────┘
                                  │
                    ┌─────────────▼───────────────┐
                    │    Scraping Orchestrator    │
                    │   (Job Queue & Workflow)    │
                    └─────────────┬───────────────┘
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        │                         │                         │
┌───────▼────────┐    ┌───────────▼──────────┐    ┌────────▼────────┐
│ URL Validation │    │  Platform Detection  │    │ Web Scraping    │
│   Service      │    │      Service         │    │    Engine       │
└────────────────┘    └──────────────────────┘    └─────────────────┘
        │                         │                         │
        └─────────────────────────┼─────────────────────────┘
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        │                         │                         │
┌───────▼────────┐    ┌───────────▼──────────┐    ┌────────▼────────┐
│ AI Extraction  │    │   Export Service     │    │   Monitoring    │
│   Service      │    │   (CSV/Excel)        │    │    System       │
└────────────────┘    └──────────────────────┘    └─────────────────┘
```

### Core Components

- **🔧 MCP Server Core**: Handles client communication and resource management
- **🔍 URL Validation Service**: Validates and categorizes e-commerce URLs
- **🏪 Platform Detection**: Identifies e-commerce platforms (Shopify, WooCommerce, Magento, etc.)
- **🕷️ Web Scraping Engine**: Playwright-based scraping with anti-bot measures
- **🧠 AI Extraction Service**: LangChain-powered attribute extraction with Dutch language support
- **📤 Export Service**: Structured data export in CSV/Excel formats
- **📊 Monitoring System**: Real-time job tracking and metrics collection
- **🎛️ Orchestrator**: Coordinates all services and manages job workflows

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd MCP-scraper

# Install main dependencies
pip install -r requirements.txt

# Install client dependencies
pip install -r client/requirements.txt

# Install testing dependencies (optional)
pip install -r tests/requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit configuration (see Configuration Guide for details)
nano .env
```

### 3. Start the MCP Server

```bash
# Start the MCP server
python -m mcp_scraper.server.main

# Or use the run script
python run_server.py
```

### 4. Use Client Interfaces

#### Command Line Interface
```bash
# Interactive CLI dashboard
python client/run_client.py cli

# Submit a job directly
python client/run_client.py submit "https://example-shop.nl/products" --format csv --max-products 100

# Monitor job progress
python client/run_client.py submit "https://shop.nl/items" --monitor
```

#### Web Dashboard
```bash
# Start web dashboard
python client/run_client.py web

# Open browser to http://localhost:8080
```

## 📖 Documentation

### Setup & Configuration
- [📋 Installation Guide](docs/installation.md) - Detailed setup instructions
- [⚙️ Configuration Guide](docs/configuration.md) - Environment and settings configuration
- [🚀 Deployment Guide](docs/deployment.md) - Production deployment instructions

### Usage & API
- [📚 API Documentation](docs/api.md) - Complete MCP API reference
- [💻 Client Usage Guide](client/README.md) - Client interface documentation
- [🧪 Testing Guide](tests/README.md) - Test suite and validation

### Development
- [🏗️ Architecture Guide](docs/architecture.md) - System design and components
- [🔧 Development Setup](docs/development.md) - Development environment setup
- [🤝 Contributing Guide](docs/contributing.md) - How to contribute to the project

## 🎯 Supported E-commerce Platforms

### Automatically Detected Platforms
- **Shopify** - Complete support with variant handling
- **WooCommerce** - WordPress-based stores
- **Magento** - Enterprise e-commerce platform
- **PrestaShop** - Open-source e-commerce solution
- **OpenCart** - Lightweight e-commerce platform

### Dutch E-commerce Sites
- **Bol.com** - Netherlands' largest online retailer
- **Coolblue** - Electronics and appliances
- **MediaMarkt** - Consumer electronics
- **Wehkamp** - Fashion and lifestyle
- **Zalando** - Fashion and shoes
- **Custom Dutch stores** - Automatic language detection

### Universal Support
- **Any e-commerce website** - AI-powered extraction adapts to any site structure
- **JavaScript-heavy sites** - Playwright handles dynamic content
- **Anti-bot protected sites** - Advanced bypass techniques

## 🌟 Key Features

### Intelligent Extraction
- **🤖 AI-Powered**: Uses LangChain with local LLM for intelligent product attribute extraction
- **🇳🇱 Dutch Language**: Native support for Dutch product descriptions and pricing
- **💰 Multi-Currency**: Handles EUR, USD, GBP with proper formatting
- **📦 Product Variants**: Extracts size, color, and other variant information

### Robust Scraping
- **🎭 Anti-Bot Measures**: User agent rotation, viewport randomization, script injection
- **🔄 Dynamic Content**: Handles JavaScript-rendered pages and infinite scroll
- **📄 Pagination**: Automatic detection and navigation of paginated results
- **⚡ Concurrent Processing**: Multiple jobs processed simultaneously

### Data Export
- **📊 CSV Export**: Clean, structured CSV files with proper encoding
- **📈 Excel Export**: Rich Excel files with formatting and multiple sheets
- **🔍 Data Validation**: Ensures data quality and consistency
- **📁 File Management**: Organized export storage with cleanup

### Monitoring & Control
- **📈 Real-time Metrics**: Job progress, success rates, performance statistics
- **🔔 Status Updates**: Live job status updates via WebSocket
- **⏹️ Job Control**: Start, stop, cancel, and retry jobs
- **📊 Dashboard**: Web-based monitoring interface

## 🧪 Testing

```bash
# Check test environment
python tests/run_tests.py check

# Run all tests
python tests/run_tests.py all --coverage

# Run specific test categories
python tests/run_tests.py unit
python tests/run_tests.py integration
python tests/run_tests.py dutch

# Generate test report
python tests/run_tests.py report
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](docs/contributing.md) for details.

### Development Setup
```bash
# Install in development mode
pip install -e .

# Install pre-commit hooks
pre-commit install

# Run tests before committing
python tests/run_tests.py all
```

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🆘 Support

- **📖 Documentation**: Check the [docs/](docs/) directory
- **🐛 Issues**: Report bugs via GitHub Issues
- **💬 Discussions**: Use GitHub Discussions for questions
- **📧 Contact**: [Your contact information]

## 🙏 Acknowledgments

- **MCP Protocol**: Built on the Model Context Protocol standard
- **Playwright**: Web scraping engine
- **LangChain**: AI integration framework
- **FastAPI**: Web dashboard framework
- **Dutch E-commerce Community**: For testing and feedback

## Target E-commerce Sites

- mijnijzerwaren.nl (Hardware/tools)
- gyzs.nl (Industrial supplies)
- hevutools.nl (Professional tools)
- onlinedeurbeslagshop.nl (Door hardware)
- groenhart.nl (Garden/outdoor equipment)
- dozon.nl (DIY/construction materials)
- deurbeslag-en-meer.nl (Door fittings)
- wovar.nl (Hardware supplies)

## Output Format

Generated CSV/Excel files include:
- Source URL
- Product Name
- Price (EUR)
- Brand
- Category
- Description
- Specifications
- Availability
- Images
- Extraction Timestamp

## Project Structure

```
mcp_scraper/
├── server/              # MCP server implementation
├── services/            # Core scraping services
├── ai/                  # AI attribute extraction
├── exporters/           # Data export functionality
├── monitoring/          # Logging and monitoring
├── client/              # MCP client dashboard
├── tests/               # Test suite
└── docs/                # Documentation
```

## Development

See [Development Guide](docs/development.md) for detailed setup and contribution instructions.

## License

MIT License - see [LICENSE](LICENSE) for details.
