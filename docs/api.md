# API Documentation

This document provides comprehensive API documentation for the MCP E-commerce Scraper.

## MCP Protocol API

The MCP E-commerce Scraper implements the Model Context Protocol (MCP) for client-server communication.

### Connection

#### Establish Connection
```json
{
  "jsonrpc": "2.0",
  "method": "initialize",
  "params": {
    "protocolVersion": "2024-11-05",
    "capabilities": {
      "resources": {},
      "tools": {},
      "prompts": {}
    },
    "clientInfo": {
      "name": "mcp-client",
      "version": "1.0.0"
    }
  },
  "id": 1
}
```

#### Response
```json
{
  "jsonrpc": "2.0",
  "result": {
    "protocolVersion": "2024-11-05",
    "capabilities": {
      "resources": {
        "subscribe": true,
        "listChanged": true
      },
      "tools": {
        "listChanged": true
      }
    },
    "serverInfo": {
      "name": "mcp-scraper",
      "version": "1.0.0"
    }
  },
  "id": 1
}
```

### Resources

#### List Available Resources
```json
{
  "jsonrpc": "2.0",
  "method": "resources/list",
  "id": 2
}
```

#### Response
```json
{
  "jsonrpc": "2.0",
  "result": {
    "resources": [
      {
        "uri": "scraper://jobs",
        "name": "Scraping Jobs",
        "description": "List of all scraping jobs",
        "mimeType": "application/json"
      },
      {
        "uri": "scraper://exports",
        "name": "Export Files",
        "description": "Available export files",
        "mimeType": "application/json"
      },
      {
        "uri": "scraper://metrics",
        "name": "System Metrics",
        "description": "Performance and system metrics",
        "mimeType": "application/json"
      }
    ]
  },
  "id": 2
}
```

#### Read Resource
```json
{
  "jsonrpc": "2.0",
  "method": "resources/read",
  "params": {
    "uri": "scraper://jobs"
  },
  "id": 3
}
```

### Tools

#### List Available Tools
```json
{
  "jsonrpc": "2.0",
  "method": "tools/list",
  "id": 4
}
```

#### Response
```json
{
  "jsonrpc": "2.0",
  "result": {
    "tools": [
      {
        "name": "scrape_url",
        "description": "Scrape products from an e-commerce URL",
        "inputSchema": {
          "type": "object",
          "properties": {
            "url": {
              "type": "string",
              "description": "E-commerce website URL to scrape"
            },
            "max_products": {
              "type": "integer",
              "description": "Maximum number of products to extract",
              "default": 100
            },
            "export_format": {
              "type": "string",
              "enum": ["csv", "excel"],
              "description": "Export format for the data",
              "default": "csv"
            }
          },
          "required": ["url"]
        }
      },
      {
        "name": "get_job_status",
        "description": "Get the status of a scraping job",
        "inputSchema": {
          "type": "object",
          "properties": {
            "job_id": {
              "type": "string",
              "description": "Unique job identifier"
            }
          },
          "required": ["job_id"]
        }
      },
      {
        "name": "cancel_job",
        "description": "Cancel a running scraping job",
        "inputSchema": {
          "type": "object",
          "properties": {
            "job_id": {
              "type": "string",
              "description": "Unique job identifier"
            }
          },
          "required": ["job_id"]
        }
      },
      {
        "name": "list_exports",
        "description": "List available export files",
        "inputSchema": {
          "type": "object",
          "properties": {
            "format": {
              "type": "string",
              "enum": ["csv", "excel", "all"],
              "description": "Filter by export format",
              "default": "all"
            }
          }
        }
      }
    ]
  },
  "id": 4
}
```

#### Call Tool - Scrape URL
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "scrape_url",
    "arguments": {
      "url": "https://example-shop.nl/products",
      "max_products": 50,
      "export_format": "csv"
    }
  },
  "id": 5
}
```

#### Response
```json
{
  "jsonrpc": "2.0",
  "result": {
    "content": [
      {
        "type": "text",
        "text": "Scraping job submitted successfully"
      }
    ],
    "isError": false,
    "meta": {
      "job_id": "job_123456789",
      "status": "queued",
      "created_at": "2024-01-15T10:30:00Z",
      "estimated_duration": 120
    }
  },
  "id": 5
}
```

## REST API (Web Dashboard)

The web dashboard provides a REST API for browser-based interactions.

### Base URL
```
http://localhost:8080/api
```

### Authentication
Currently, authentication is optional. When enabled, use JWT tokens:

```http
Authorization: Bearer <jwt_token>
```

### Endpoints

#### Submit Scraping Job
```http
POST /api/scrape
Content-Type: application/json

{
  "url": "https://example-shop.nl/products",
  "max_products": 100,
  "export_format": "csv"
}
```

#### Response
```json
{
  "success": true,
  "data": {
    "job_id": "job_123456789",
    "status": "queued",
    "created_at": "2024-01-15T10:30:00Z",
    "url": "https://example-shop.nl/products",
    "max_products": 100,
    "export_format": "csv"
  }
}
```

#### Get Job Status
```http
GET /api/jobs/{job_id}
```

#### Response
```json
{
  "success": true,
  "data": {
    "job_id": "job_123456789",
    "status": "running",
    "progress": 45,
    "products_found": 23,
    "created_at": "2024-01-15T10:30:00Z",
    "started_at": "2024-01-15T10:30:15Z",
    "estimated_completion": "2024-01-15T10:32:00Z",
    "url": "https://example-shop.nl/products",
    "platform": "shopify",
    "export_format": "csv"
  }
}
```

#### List Jobs
```http
GET /api/jobs?status=running&limit=10&offset=0
```

#### Response
```json
{
  "success": true,
  "data": {
    "jobs": [
      {
        "job_id": "job_123456789",
        "status": "completed",
        "url": "https://example-shop.nl/products",
        "products_found": 50,
        "created_at": "2024-01-15T10:30:00Z",
        "completed_at": "2024-01-15T10:32:30Z"
      }
    ],
    "total": 1,
    "limit": 10,
    "offset": 0
  }
}
```

#### Cancel Job
```http
DELETE /api/jobs/{job_id}
```

#### Response
```json
{
  "success": true,
  "message": "Job cancelled successfully"
}
```

#### Download Export
```http
GET /api/exports/{job_id}/download
```

Returns the export file with appropriate Content-Type header.

#### List Exports
```http
GET /api/exports?format=csv
```

#### Response
```json
{
  "success": true,
  "data": {
    "exports": [
      {
        "job_id": "job_123456789",
        "filename": "products_20240115_103000.csv",
        "format": "csv",
        "size": 1024000,
        "created_at": "2024-01-15T10:32:30Z",
        "download_url": "/api/exports/job_123456789/download"
      }
    ]
  }
}
```

#### System Metrics
```http
GET /api/metrics
```

#### Response
```json
{
  "success": true,
  "data": {
    "system": {
      "cpu_usage": 45.2,
      "memory_usage": 67.8,
      "disk_usage": 23.1,
      "uptime": 86400
    },
    "scraper": {
      "active_jobs": 3,
      "completed_jobs": 127,
      "failed_jobs": 5,
      "total_products_scraped": 15420
    },
    "performance": {
      "avg_job_duration": 145.6,
      "avg_products_per_minute": 12.3,
      "success_rate": 96.2
    }
  }
}
```

#### Health Check
```http
GET /api/health
```

#### Response
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "version": "1.0.0",
  "services": {
    "mcp_server": "healthy",
    "web_dashboard": "healthy",
    "redis": "healthy",
    "ai_service": "healthy"
  }
}
```

## WebSocket API

Real-time updates are provided via WebSocket connections.

### Connection
```javascript
const ws = new WebSocket('ws://localhost:8080/ws');
```

### Message Types

#### Job Status Updates
```json
{
  "type": "job_status",
  "data": {
    "job_id": "job_123456789",
    "status": "running",
    "progress": 45,
    "products_found": 23
  }
}
```

#### System Metrics Updates
```json
{
  "type": "metrics",
  "data": {
    "cpu_usage": 45.2,
    "memory_usage": 67.8,
    "active_jobs": 3
  }
}
```

#### Job Completion
```json
{
  "type": "job_completed",
  "data": {
    "job_id": "job_123456789",
    "status": "completed",
    "products_found": 50,
    "export_file": "products_20240115_103000.csv"
  }
}
```

#### Error Notifications
```json
{
  "type": "error",
  "data": {
    "job_id": "job_123456789",
    "error": "Failed to access website",
    "details": "Connection timeout after 30 seconds"
  }
}
```

## Data Models

### Job Model
```json
{
  "job_id": "string",
  "status": "queued|running|completed|failed|cancelled",
  "url": "string",
  "max_products": "integer",
  "export_format": "csv|excel",
  "platform": "string|null",
  "progress": "integer (0-100)",
  "products_found": "integer",
  "created_at": "datetime",
  "started_at": "datetime|null",
  "completed_at": "datetime|null",
  "error_message": "string|null",
  "export_file": "string|null"
}
```

### Product Model
```json
{
  "name": "string",
  "price": "number",
  "currency": "string",
  "description": "string",
  "image_url": "string",
  "product_url": "string",
  "sku": "string|null",
  "brand": "string|null",
  "category": "string|null",
  "availability": "string",
  "rating": "number|null",
  "review_count": "integer|null",
  "variants": "array|null"
}
```

### Export Model
```json
{
  "job_id": "string",
  "filename": "string",
  "format": "csv|excel",
  "size": "integer",
  "created_at": "datetime",
  "download_url": "string"
}
```

## Error Handling

### Error Response Format
```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable error message",
    "details": "Additional error details"
  }
}
```

### Common Error Codes

- `INVALID_URL`: The provided URL is not valid or accessible
- `UNSUPPORTED_SITE`: The website is not supported for scraping
- `JOB_NOT_FOUND`: The specified job ID does not exist
- `JOB_ALREADY_CANCELLED`: The job has already been cancelled
- `RATE_LIMIT_EXCEEDED`: Too many requests in a short time
- `INTERNAL_ERROR`: An internal server error occurred
- `VALIDATION_ERROR`: Request validation failed
- `AUTHENTICATION_ERROR`: Authentication failed or required

## Rate Limiting

The API implements rate limiting to prevent abuse:

- **Default Limit**: 60 requests per minute per IP
- **Headers**: Rate limit information is included in response headers
  - `X-RateLimit-Limit`: Maximum requests per window
  - `X-RateLimit-Remaining`: Remaining requests in current window
  - `X-RateLimit-Reset`: Time when the rate limit resets

## SDK Examples

### Python SDK
```python
from mcp_scraper_client import MCPScraperClient

# Initialize client
client = MCPScraperClient("http://localhost:8000")

# Submit scraping job
job = await client.scrape_url(
    url="https://example-shop.nl/products",
    max_products=100,
    export_format="csv"
)

# Monitor job progress
async for status in client.monitor_job(job.job_id):
    print(f"Progress: {status.progress}%")
    if status.status == "completed":
        break

# Download results
export_data = await client.download_export(job.job_id)
```

### JavaScript SDK
```javascript
import { MCPScraperClient } from 'mcp-scraper-client';

// Initialize client
const client = new MCPScraperClient('http://localhost:8080');

// Submit scraping job
const job = await client.scrapeUrl({
  url: 'https://example-shop.nl/products',
  maxProducts: 100,
  exportFormat: 'csv'
});

// Monitor via WebSocket
client.onJobUpdate(job.jobId, (status) => {
  console.log(`Progress: ${status.progress}%`);
});
```

## Testing the API

### Using curl
```bash
# Submit job
curl -X POST http://localhost:8080/api/scrape \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example-shop.nl/products", "max_products": 10}'

# Check job status
curl http://localhost:8080/api/jobs/job_123456789

# Download export
curl -O http://localhost:8080/api/exports/job_123456789/download
```

### Using Python requests
```python
import requests

# Submit job
response = requests.post('http://localhost:8080/api/scrape', json={
    'url': 'https://example-shop.nl/products',
    'max_products': 10,
    'export_format': 'csv'
})

job_data = response.json()
job_id = job_data['data']['job_id']

# Monitor job
import time
while True:
    status_response = requests.get(f'http://localhost:8080/api/jobs/{job_id}')
    status = status_response.json()['data']['status']
    
    if status == 'completed':
        break
    elif status == 'failed':
        print("Job failed")
        break
    
    time.sleep(5)

# Download export
export_response = requests.get(f'http://localhost:8080/api/exports/{job_id}/download')
with open('products.csv', 'wb') as f:
    f.write(export_response.content)
```
