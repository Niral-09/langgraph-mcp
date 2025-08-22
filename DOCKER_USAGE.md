# 🐳 Docker Usage Guide - MCP E-commerce Scraper

This guide shows you how to use the MCP E-commerce Scraper with Docker to scrape websites like **https://www.mijnijzerwaren.nl/** and get the data easily.

## 🚀 Quick Start

### 1. Start the System

```bash
# Start all services
docker-compose up -d

# Or start just the scraper and database
docker-compose up -d mcp-scraper redis
```

### 2. Access the Web Interface

Open your browser and go to: **http://localhost:8080**

The web interface allows you to:
- ✅ Enter any e-commerce URL
- ✅ Choose export format (CSV or Excel)
- ✅ Set maximum products to scrape
- ✅ View exported files
- ✅ Get CLI commands for advanced usage

### 3. Scrape Your Website

**For https://www.mijnijzerwaren.nl/:**

#### Option A: Web Interface (Easiest)
1. Go to http://localhost:8080
2. Enter `https://www.mijnijzerwaren.nl/` in the URL field
3. Choose CSV or Excel format
4. Set max products (e.g., 50)
5. Click "Start Scraping"

#### Option B: Command Line Scripts ✅ **WORKING**

**Windows:**
```cmd
# Simple scraping (creates CSV with 5 products)
scrape.bat "https://www.mijnijzerwaren.nl/"

# With custom settings
scrape.bat "https://www.mijnijzerwaren.nl/" excel 100

# Check what files were created
scrape.bat list

# Copy files to your computer
scrape.bat copy
```

**Linux/Mac:**
```bash
# Simple scraping
python docker_scraper.py scrape "https://www.mijnijzerwaren.nl/"

# With custom settings
python docker_scraper.py scrape "https://www.mijnijzerwaren.nl/" excel 100

# Check files
python docker_scraper.py list

# Copy files locally
python docker_scraper.py copy ./my-exports
```

## 📁 Getting Your Data

### Method 1: Web Interface
- Go to http://localhost:8080
- Click "Refresh Files" to see new exports
- Files are listed with sizes and timestamps

### Method 2: Copy from Container
```bash
# Copy all exports to local directory
docker cp mcp-scraper:/app/exports/ ./my-data/

# List files in container
docker exec mcp-scraper ls -la /app/exports/
```

### Method 3: Direct Access
The Docker setup mounts the exports directory, so files appear in:
- `./exports/` (in your project directory)

## 🛠️ Advanced Usage

### Manual Docker Commands

```bash
# Submit a scraping job directly
docker exec -it mcp-scraper python -c "
import asyncio
from client.mcp_client import MCPScraperClient

async def scrape():
    client = MCPScraperClient()
    await client.connect()
    result = await client.scrape_url('https://www.mijnijzerwaren.nl/', 'csv', 50)
    print('Job submitted:', result)
    await client.disconnect()

asyncio.run(scrape())
"

# Check container logs
docker logs mcp-scraper

# Access container shell
docker exec -it mcp-scraper bash

# Check system status
docker exec mcp-scraper python -c "
import psutil
print(f'CPU: {psutil.cpu_percent()}%')
print(f'Memory: {psutil.virtual_memory().percent}%')
"
```

### Environment Configuration

Create or modify `.env` file:
```env
# AI Configuration
ENABLE_AI_EXTRACTION=true
OPENAI_API_KEY=your_openai_key_here

# Scraping Settings
MAX_CONCURRENT_JOBS=3
DEFAULT_MAX_PRODUCTS=100
REQUEST_DELAY=1.0

# Export Settings
DEFAULT_EXPORT_FORMAT=csv
EXPORT_INCLUDE_IMAGES=true
```

## 📊 Monitoring

### Web Dashboard
- **URL:** http://localhost:8080
- **Features:** Real-time status, file management, job submission

### Prometheus Metrics (Optional)
```bash
# Start monitoring stack
docker-compose --profile monitoring up -d

# Access Prometheus: http://localhost:9090
# Access Grafana: http://localhost:3000 (admin/admin)
```

### Container Health
```bash
# Check health status
docker ps --filter name=mcp-scraper

# View health check logs
docker inspect mcp-scraper | grep -A 10 Health
```

## 🔧 Troubleshooting

### Container Won't Start
```bash
# Check logs
docker logs mcp-scraper

# Restart services
docker-compose restart

# Rebuild if needed
docker-compose build --no-cache mcp-scraper
```

### No Data Extracted
1. **Check AI Configuration:**
   ```bash
   docker exec mcp-scraper env | grep AI
   ```

2. **Verify Website Access:**
   ```bash
   docker exec mcp-scraper curl -I https://www.mijnijzerwaren.nl/
   ```

3. **Check Playwright:**
   ```bash
   docker exec mcp-scraper python -c "
   from playwright.sync_api import sync_playwright
   with sync_playwright() as p:
       browser = p.chromium.launch()
       print('Playwright working!')
       browser.close()
   "
   ```

### Permission Issues
```bash
# Fix file permissions
sudo chown -R $USER:$USER ./exports ./data ./logs

# Or use Docker user
docker exec -u root mcp-scraper chown -R appuser:appuser /app/exports
```

## 📋 File Formats

### CSV Output
- **Location:** `./exports/job_<id>.csv`
- **Contains:** Product name, price, description, specifications, images
- **Encoding:** UTF-8 with BOM (Excel-compatible)

### Excel Output
- **Location:** `./exports/job_<id>.xlsx`
- **Features:** Formatted headers, auto-sized columns, multiple sheets
- **Sheets:** Products, Summary, Metadata

## 🌐 Supported Websites

The scraper works with:
- ✅ **Dutch e-commerce sites** (like mijnijzerwaren.nl)
- ✅ **Shopify stores**
- ✅ **WooCommerce sites**
- ✅ **Magento stores**
- ✅ **Custom e-commerce platforms**

## 🔒 Security Notes

- Container runs as non-root user
- No sensitive data in logs
- Network isolation with Docker networks
- Optional SSL/TLS with nginx proxy

## 📞 Support

If you encounter issues:
1. Check the logs: `docker logs mcp-scraper`
2. Verify container status: `docker ps`
3. Test basic functionality: `python docker-scrape.py status`
4. Review the web dashboard: http://localhost:8080

---

**Happy Scraping! 🕷️**
