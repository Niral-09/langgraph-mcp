# MCP Scraper Client

This directory contains client interfaces for interacting with the MCP Scraper server.

## Available Clients

### 1. Command Line Interface (CLI)
Interactive terminal-based dashboard for managing scraping jobs.

### 2. Web Dashboard
Modern web-based interface with real-time updates and monitoring.

## Installation

```bash
# Install client dependencies
pip install -r client/requirements.txt
```

## Usage

### CLI Client

```bash
# Run interactive CLI dashboard
python client/run_client.py cli

# Test connection to server
python client/run_client.py test

# Submit a scraping job
python client/run_client.py submit "https://example-shop.nl/products" --format csv --max-products 100

# Submit and monitor job
python client/run_client.py submit "https://example-shop.nl/products" --monitor

# Check job status
python client/run_client.py status <job_id>

# List all jobs
python client/run_client.py jobs

# List jobs by status
python client/run_client.py jobs --status completed
```

### Web Dashboard

```bash
# Run web dashboard (default: http://localhost:8080)
python client/run_client.py web

# Run on custom host/port
python client/run_client.py web --host 0.0.0.0 --port 3000
```

### Server Configuration

By default, clients connect to `http://localhost:8000`. To use a different server:

```bash
# Connect to remote server
python client/run_client.py --server http://your-server:8000 cli
```

## Features

### CLI Dashboard
- Interactive command-line interface
- Real-time job monitoring
- Job submission and management
- Metrics viewing
- Export file downloads

### Web Dashboard
- Modern responsive web interface
- Real-time updates via WebSocket
- Job submission form
- Live metrics display
- Job status monitoring
- Export file management

## Commands Reference

### CLI Commands
- `help` - Show available commands
- `scrape <url> [format] [max_products]` - Submit scraping job
- `status <job_id>` - Get job status
- `jobs [status]` - List jobs
- `monitor <job_id>` - Monitor job until completion
- `download <job_id> [format]` - Download export file
- `metrics` - Show server metrics
- `quit/exit` - Exit dashboard

### Web Dashboard Features
- **Job Submission**: Submit new scraping jobs with custom parameters
- **Real-time Monitoring**: Live updates of job status and metrics
- **Job Management**: View, filter, and manage all scraping jobs
- **Export Downloads**: Download completed job exports
- **System Metrics**: Monitor server performance and resource usage

## API Endpoints (Web Dashboard)

- `GET /` - Dashboard interface
- `GET /api/jobs` - List jobs
- `GET /api/jobs/{job_id}` - Get job status
- `POST /api/scrape` - Submit scraping job
- `GET /api/metrics` - Get server metrics
- `GET /api/download/{job_id}` - Download export file
- `WebSocket /ws` - Real-time updates

## Examples

### Submit a Job via CLI
```bash
python client/run_client.py submit "https://bol.com/nl/s/?searchtext=laptop" --format excel --max-products 50 --monitor
```

### Monitor Multiple Jobs
```bash
# Terminal 1: Submit job
python client/run_client.py submit "https://shop1.nl/products"

# Terminal 2: Monitor all jobs
python client/run_client.py cli
# Then use 'jobs' command to see all jobs
```

### Web Dashboard Usage
1. Start the web dashboard: `python client/run_client.py web`
2. Open browser to `http://localhost:8080`
3. Submit jobs using the form
4. Monitor progress in real-time
5. Download exports when jobs complete

## Troubleshooting

### Connection Issues
- Ensure MCP server is running on the specified URL
- Check firewall settings
- Verify server URL format (include http:// or https://)

### Web Dashboard Issues
- Check browser console for JavaScript errors
- Ensure WebSocket connections are allowed
- Try refreshing the page

### CLI Issues
- Use `test` command to verify server connectivity
- Check server logs for error details
- Ensure proper Python environment activation
