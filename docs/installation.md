# Installation Guide

This guide provides detailed instructions for installing and setting up the MCP E-commerce Scraper.

## System Requirements

### Minimum Requirements
- **Python**: 3.11 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB free space
- **OS**: Windows 10+, macOS 10.15+, or Linux (Ubuntu 20.04+)

### Recommended Requirements
- **Python**: 3.11 or 3.12
- **RAM**: 16GB for large-scale scraping
- **Storage**: 10GB+ for data exports and logs
- **CPU**: Multi-core processor for concurrent processing

## Installation Methods

### Method 1: Standard Installation

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd MCP-scraper
   ```

2. **Create Virtual Environment**
   ```bash
   # Using venv
   python -m venv venv
   
   # Activate on Windows
   venv\Scripts\activate
   
   # Activate on macOS/Linux
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   # Install main package dependencies
   pip install -r requirements.txt
   
   # Install client dependencies
   pip install -r client/requirements.txt
   
   # Install testing dependencies (optional)
   pip install -r tests/requirements.txt
   ```

4. **Install Playwright Browsers**
   ```bash
   playwright install chromium
   ```

5. **Install Package in Development Mode**
   ```bash
   pip install -e .
   ```

### Method 2: Docker Installation

1. **Build Docker Image**
   ```bash
   docker build -t mcp-scraper .
   ```

2. **Run Container**
   ```bash
   docker run -p 8000:8000 -p 8080:8080 mcp-scraper
   ```

### Method 3: Production Installation

1. **System Dependencies**
   ```bash
   # Ubuntu/Debian
   sudo apt update
   sudo apt install python3.11 python3.11-venv python3-pip
   
   # CentOS/RHEL
   sudo yum install python3.11 python3-pip
   
   # macOS (with Homebrew)
   brew install python@3.11
   ```

2. **Create Production User**
   ```bash
   sudo useradd -m -s /bin/bash mcp-scraper
   sudo su - mcp-scraper
   ```

3. **Install Application**
   ```bash
   git clone <repository-url> /opt/mcp-scraper
   cd /opt/mcp-scraper
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   playwright install chromium
   ```

## Configuration

### Environment Variables

1. **Copy Environment Template**
   ```bash
   cp .env.example .env
   ```

2. **Edit Configuration**
   ```bash
   nano .env
   ```

### Required Configuration

```bash
# Server Configuration
MCP_SERVER_HOST=localhost
MCP_SERVER_PORT=8000
WEB_DASHBOARD_HOST=0.0.0.0
WEB_DASHBOARD_PORT=8080

# Data Directories
EXPORT_DIR=./exports
LOG_DIR=./logs
DATA_DIR=./data

# Scraping Configuration
MAX_CONCURRENT_JOBS=5
SCRAPING_TIMEOUT=300
MAX_PRODUCTS_PER_JOB=1000

# AI Configuration
ENABLE_AI_EXTRACTION=true
AI_MODEL_PROVIDER=openai  # or ollama
OPENAI_API_KEY=your_openai_key_here
OLLAMA_BASE_URL=http://localhost:11434

# Logging
LOG_LEVEL=INFO
ENABLE_STRUCTURED_LOGGING=true
```

### Optional Configuration

```bash
# Performance Tuning
BROWSER_POOL_SIZE=3
REQUEST_DELAY_MIN=1
REQUEST_DELAY_MAX=3
RETRY_ATTEMPTS=3

# Security
ENABLE_RATE_LIMITING=true
MAX_REQUESTS_PER_MINUTE=60

# Monitoring
ENABLE_METRICS=true
METRICS_RETENTION_DAYS=30
```

## Verification

### 1. Test Installation

```bash
# Check Python version
python --version

# Check package installation
python -c "import mcp_scraper; print('✅ Package installed successfully')"

# Check dependencies
python -c "import playwright, langchain, fastapi; print('✅ Dependencies installed')"
```

### 2. Test Environment

```bash
# Run environment check
python tests/run_tests.py check
```

### 3. Start Services

```bash
# Start MCP server (Terminal 1)
python -m mcp_scraper.server.main

# Start web dashboard (Terminal 2)
python client/run_client.py web

# Test CLI client (Terminal 3)
python client/run_client.py test
```

### 4. Verify Functionality

```bash
# Submit test job
python client/run_client.py submit "https://example-shop.com/products" --format csv --max-products 5
```

## Troubleshooting

### Common Issues

#### Python Version Issues
```bash
# Check Python version
python --version

# If using wrong version, specify Python 3.11
python3.11 -m venv venv
```

#### Permission Issues
```bash
# Fix permissions on Linux/macOS
chmod +x run_server.py
chmod +x client/run_client.py
chmod +x tests/run_tests.py
```

#### Playwright Installation Issues
```bash
# Reinstall Playwright
pip uninstall playwright
pip install playwright
playwright install chromium

# On Linux, install system dependencies
sudo playwright install-deps
```

#### Import Errors
```bash
# Ensure package is installed in development mode
pip install -e .

# Check PYTHONPATH
echo $PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

#### Port Conflicts
```bash
# Check if ports are in use
netstat -an | grep 8000
netstat -an | grep 8080

# Kill processes using ports
sudo lsof -ti:8000 | xargs kill -9
sudo lsof -ti:8080 | xargs kill -9
```

### Platform-Specific Issues

#### Windows
- **PowerShell Execution Policy**: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
- **Long Path Support**: Enable in Windows settings or use `\\?\` prefix
- **Antivirus**: Add project directory to exclusions

#### macOS
- **Xcode Command Line Tools**: `xcode-select --install`
- **Homebrew**: Install if not present: `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`

#### Linux
- **System Dependencies**: `sudo apt install build-essential python3-dev`
- **Browser Dependencies**: `sudo playwright install-deps`

## Performance Optimization

### System Tuning

1. **Increase File Limits**
   ```bash
   # Add to /etc/security/limits.conf
   * soft nofile 65536
   * hard nofile 65536
   ```

2. **Memory Settings**
   ```bash
   # For large-scale scraping
   export PYTHONHASHSEED=0
   export MALLOC_ARENA_MAX=2
   ```

3. **Browser Optimization**
   ```bash
   # Disable unnecessary browser features
   export PLAYWRIGHT_BROWSERS_PATH=/opt/playwright
   ```

### Configuration Tuning

```bash
# High-performance configuration
MAX_CONCURRENT_JOBS=10
BROWSER_POOL_SIZE=5
SCRAPING_TIMEOUT=600
MAX_PRODUCTS_PER_JOB=5000
```

## Next Steps

After successful installation:

1. **Read Configuration Guide**: [configuration.md](configuration.md)
2. **Review API Documentation**: [api.md](api.md)
3. **Try Client Interfaces**: [../client/README.md](../client/README.md)
4. **Run Tests**: [../tests/README.md](../tests/README.md)
5. **Deploy to Production**: [deployment.md](deployment.md)

## Support

If you encounter issues during installation:

1. **Check System Requirements**: Ensure your system meets minimum requirements
2. **Review Error Messages**: Look for specific error details
3. **Check Documentation**: Review relevant documentation sections
4. **Search Issues**: Check GitHub Issues for similar problems
5. **Create Issue**: If problem persists, create a detailed issue report
