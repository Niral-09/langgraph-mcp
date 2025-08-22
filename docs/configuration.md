# Configuration Guide

This guide covers all configuration options for the MCP E-commerce Scraper.

## Configuration Files

### Environment Variables (.env)

The primary configuration is done through environment variables in the `.env` file:

```bash
# Copy the template
cp .env.example .env
```

### Configuration Sections

## Server Configuration

### MCP Server Settings
```bash
# MCP server host and port
MCP_SERVER_HOST=localhost
MCP_SERVER_PORT=8000

# Enable/disable MCP server
ENABLE_MCP_SERVER=true

# Server timeout settings
SERVER_TIMEOUT=300
CLIENT_TIMEOUT=60
```

### Web Dashboard Settings
```bash
# Web dashboard host and port
WEB_DASHBOARD_HOST=0.0.0.0
WEB_DASHBOARD_PORT=8080

# Enable/disable web dashboard
ENABLE_WEB_DASHBOARD=true

# Dashboard security
DASHBOARD_SECRET_KEY=your-secret-key-here
ENABLE_DASHBOARD_AUTH=false
```

## Data Storage Configuration

### Directory Settings
```bash
# Base data directory
DATA_DIR=./data

# Export files directory
EXPORT_DIR=./exports

# Log files directory
LOG_DIR=./logs

# Temporary files directory
TEMP_DIR=./temp

# Cache directory
CACHE_DIR=./cache
```

### File Management
```bash
# Maximum export file size (MB)
MAX_EXPORT_FILE_SIZE=100

# Export file retention (days)
EXPORT_RETENTION_DAYS=30

# Log file retention (days)
LOG_RETENTION_DAYS=7

# Automatic cleanup
ENABLE_AUTO_CLEANUP=true
```

## Scraping Configuration

### Job Settings
```bash
# Maximum concurrent jobs
MAX_CONCURRENT_JOBS=5

# Maximum products per job
MAX_PRODUCTS_PER_JOB=1000

# Default export format (csv, excel)
DEFAULT_EXPORT_FORMAT=csv

# Job timeout (seconds)
SCRAPING_TIMEOUT=300

# Job retry attempts
RETRY_ATTEMPTS=3
```

### Browser Settings
```bash
# Browser pool size
BROWSER_POOL_SIZE=3

# Browser timeout (seconds)
BROWSER_TIMEOUT=30

# Headless mode
BROWSER_HEADLESS=true

# Browser user data directory
BROWSER_USER_DATA_DIR=./browser_data
```

### Anti-Bot Configuration
```bash
# Enable anti-bot measures
ENABLE_ANTI_BOT=true

# Request delay range (seconds)
REQUEST_DELAY_MIN=1
REQUEST_DELAY_MAX=3

# User agent rotation
ENABLE_USER_AGENT_ROTATION=true

# Viewport randomization
ENABLE_VIEWPORT_RANDOMIZATION=true

# Proxy settings (optional)
PROXY_ENABLED=false
PROXY_URL=http://proxy:8080
PROXY_USERNAME=
PROXY_PASSWORD=
```

## AI Configuration

### AI Provider Settings
```bash
# Enable AI extraction
ENABLE_AI_EXTRACTION=true

# AI model provider (openai, ollama, anthropic)
AI_MODEL_PROVIDER=openai

# Model name
AI_MODEL_NAME=gpt-3.5-turbo

# AI timeout (seconds)
AI_TIMEOUT=60
```

### OpenAI Configuration
```bash
# OpenAI API key
OPENAI_API_KEY=your_openai_api_key_here

# OpenAI organization (optional)
OPENAI_ORGANIZATION=

# OpenAI base URL (for custom endpoints)
OPENAI_BASE_URL=https://api.openai.com/v1

# Model parameters
OPENAI_TEMPERATURE=0.1
OPENAI_MAX_TOKENS=2000
```

### Ollama Configuration
```bash
# Ollama base URL
OLLAMA_BASE_URL=http://localhost:11434

# Ollama model name
OLLAMA_MODEL=llama2

# Ollama timeout
OLLAMA_TIMEOUT=120
```

### AI Extraction Settings
```bash
# Enable confidence scoring
ENABLE_CONFIDENCE_SCORING=true

# Minimum confidence threshold
MIN_CONFIDENCE_THRESHOLD=0.7

# Enable Dutch language processing
ENABLE_DUTCH_PROCESSING=true

# Fallback to rule-based extraction
ENABLE_FALLBACK_EXTRACTION=true
```

## Monitoring and Logging

### Logging Configuration
```bash
# Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_LEVEL=INFO

# Enable structured logging
ENABLE_STRUCTURED_LOGGING=true

# Log format
LOG_FORMAT=json

# Enable file logging
ENABLE_FILE_LOGGING=true

# Enable console logging
ENABLE_CONSOLE_LOGGING=true
```

### Metrics Configuration
```bash
# Enable metrics collection
ENABLE_METRICS=true

# Metrics retention (days)
METRICS_RETENTION_DAYS=30

# Enable performance monitoring
ENABLE_PERFORMANCE_MONITORING=true

# Enable system metrics
ENABLE_SYSTEM_METRICS=true
```

### Monitoring Settings
```bash
# Health check interval (seconds)
HEALTH_CHECK_INTERVAL=60

# Job status update interval (seconds)
STATUS_UPDATE_INTERVAL=5

# Enable real-time updates
ENABLE_REALTIME_UPDATES=true
```

## Security Configuration

### Rate Limiting
```bash
# Enable rate limiting
ENABLE_RATE_LIMITING=true

# Maximum requests per minute
MAX_REQUESTS_PER_MINUTE=60

# Rate limit window (seconds)
RATE_LIMIT_WINDOW=60
```

### Security Headers
```bash
# Enable security headers
ENABLE_SECURITY_HEADERS=true

# CORS settings
CORS_ORIGINS=["http://localhost:3000", "http://localhost:8080"]
CORS_METHODS=["GET", "POST", "PUT", "DELETE"]
CORS_HEADERS=["*"]
```

### Authentication (Optional)
```bash
# Enable authentication
ENABLE_AUTHENTICATION=false

# JWT secret key
JWT_SECRET_KEY=your-jwt-secret-here

# Token expiration (hours)
TOKEN_EXPIRATION_HOURS=24
```

## Performance Configuration

### Concurrency Settings
```bash
# Worker thread pool size
WORKER_POOL_SIZE=10

# Async task pool size
ASYNC_POOL_SIZE=20

# Database connection pool size
DB_POOL_SIZE=10
```

### Memory Management
```bash
# Maximum memory usage (MB)
MAX_MEMORY_USAGE=2048

# Enable memory monitoring
ENABLE_MEMORY_MONITORING=true

# Memory cleanup interval (seconds)
MEMORY_CLEANUP_INTERVAL=300
```

### Caching
```bash
# Enable caching
ENABLE_CACHING=true

# Cache TTL (seconds)
CACHE_TTL=3600

# Cache size limit (MB)
CACHE_SIZE_LIMIT=512

# Cache backend (memory, redis)
CACHE_BACKEND=memory

# Redis settings (if using Redis cache)
REDIS_URL=redis://localhost:6379/0
```

## Platform-Specific Configuration

### Dutch E-commerce Settings
```bash
# Enable Dutch language support
ENABLE_DUTCH_LANGUAGE=true

# Dutch currency handling
DEFAULT_CURRENCY=EUR
CURRENCY_LOCALE=nl_NL

# Dutch date format
DATE_FORMAT=%d-%m-%Y

# Dutch number format
NUMBER_FORMAT=european
```

### Platform Detection
```bash
# Enable platform detection
ENABLE_PLATFORM_DETECTION=true

# Platform-specific optimizations
ENABLE_SHOPIFY_OPTIMIZATION=true
ENABLE_WOOCOMMERCE_OPTIMIZATION=true
ENABLE_MAGENTO_OPTIMIZATION=true
```

## Development Configuration

### Debug Settings
```bash
# Enable debug mode
DEBUG=false

# Enable development mode
DEVELOPMENT_MODE=false

# Enable hot reload
ENABLE_HOT_RELOAD=false

# Enable debug logging
ENABLE_DEBUG_LOGGING=false
```

### Testing Configuration
```bash
# Test environment
TEST_ENVIRONMENT=false

# Mock external services
MOCK_EXTERNAL_SERVICES=false

# Test data directory
TEST_DATA_DIR=./test_data
```

## Configuration Validation

### Validation Script
```bash
# Run configuration validation
python -m mcp_scraper.utils.validate_config
```

### Required Settings
The following settings are required:
- `MCP_SERVER_HOST`
- `MCP_SERVER_PORT`
- `DATA_DIR`
- `EXPORT_DIR`
- `LOG_DIR`

### Optional Settings
All other settings have sensible defaults and are optional.

## Environment-Specific Configurations

### Development Environment
```bash
# .env.development
DEBUG=true
LOG_LEVEL=DEBUG
MAX_CONCURRENT_JOBS=2
ENABLE_HOT_RELOAD=true
```

### Production Environment
```bash
# .env.production
DEBUG=false
LOG_LEVEL=INFO
MAX_CONCURRENT_JOBS=10
ENABLE_RATE_LIMITING=true
ENABLE_SECURITY_HEADERS=true
```

### Testing Environment
```bash
# .env.testing
TEST_ENVIRONMENT=true
LOG_LEVEL=WARNING
MOCK_EXTERNAL_SERVICES=true
```

## Configuration Best Practices

### Security
1. **Never commit sensitive data** to version control
2. **Use strong secret keys** for production
3. **Enable rate limiting** in production
4. **Use HTTPS** in production environments

### Performance
1. **Tune concurrent jobs** based on system resources
2. **Enable caching** for better performance
3. **Monitor memory usage** and adjust limits
4. **Use appropriate timeouts**

### Monitoring
1. **Enable structured logging** for better analysis
2. **Set appropriate log levels** for each environment
3. **Enable metrics collection** for monitoring
4. **Configure retention policies** to manage disk space

## Troubleshooting Configuration

### Common Issues

#### Invalid Configuration
```bash
# Check configuration syntax
python -c "from mcp_scraper.utils.config import Config; Config()"
```

#### Missing Environment Variables
```bash
# List all required variables
python -m mcp_scraper.utils.list_config_vars
```

#### Permission Issues
```bash
# Check directory permissions
ls -la ./data ./exports ./logs
```

### Configuration Debugging
```bash
# Print current configuration
python -c "from mcp_scraper.utils.config import config; print(config.dict())"
```

## Next Steps

After configuring the system:

1. **Test Configuration**: Run validation scripts
2. **Start Services**: Launch MCP server and dashboard
3. **Monitor Logs**: Check for configuration warnings
4. **Tune Performance**: Adjust settings based on usage
5. **Review Security**: Ensure production security settings
