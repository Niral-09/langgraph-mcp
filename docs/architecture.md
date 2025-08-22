# Architecture Guide

This document provides a detailed overview of the MCP E-commerce Scraper architecture.

## System Overview

The MCP E-commerce Scraper is built as a modular, scalable system following the Model Context Protocol (MCP) specification. It uses a microservices-inspired architecture with clear separation of concerns.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client Layer                             │
├─────────────────┬─────────────────┬─────────────────────────────┤
│   MCP Clients   │  Web Dashboard  │      CLI Client             │
│   (External)    │   (FastAPI)     │     (Python)                │
└─────────┬───────┴─────────┬───────┴─────────┬───────────────────┘
          │                 │                 │
          └─────────────────┼─────────────────┘
                            │
┌─────────────────────────────────────────────────────────────────┐
│                    Communication Layer                          │
├─────────────────────────────────────────────────────────────────┤
│              MCP Protocol Server (Python SDK)                  │
│           • JSON-RPC 2.0 over stdio/websocket                  │
│           • Resource management                                │
│           • Tool execution                                     │
└─────────────────────────┬───────────────────────────────────────┘
                          │
┌─────────────────────────────────────────────────────────────────┐
│                   Orchestration Layer                          │
├─────────────────────────────────────────────────────────────────┤
│                 Scraping Orchestrator                          │
│           • Job queue management                               │
│           • Service coordination                               │
│           • Workflow execution                                 │
└─────────────────────────┬───────────────────────────────────────┘
                          │
┌─────────────────────────────────────────────────────────────────┐
│                     Service Layer                              │
├─────────────┬─────────────┬─────────────┬─────────────┬─────────┤
│ URL         │ Platform    │ Web         │ AI          │ Export  │
│ Validation  │ Detection   │ Scraping    │ Extraction  │ Service │
│ Service     │ Service     │ Engine      │ Service     │         │
└─────────────┴─────────────┴─────────────┴─────────────┴─────────┘
                          │
┌─────────────────────────────────────────────────────────────────┐
│                   Infrastructure Layer                         │
├─────────────┬─────────────┬─────────────┬─────────────┬─────────┤
│ Monitoring  │ Logging     │ Caching     │ Storage     │ Config  │
│ System      │ System      │ (Redis)     │ (Files)     │ Mgmt    │
└─────────────┴─────────────┴─────────────┴─────────────┴─────────┘
```

## Core Components

### 1. MCP Server Core

**Location**: `mcp_scraper/server/main.py`

The MCP Server Core implements the Model Context Protocol specification and serves as the main entry point for client communications.

**Responsibilities**:
- Handle MCP protocol communication (JSON-RPC 2.0)
- Manage client connections and sessions
- Route requests to appropriate handlers
- Provide resource and tool discovery
- Handle authentication and authorization

**Key Classes**:
- `MCPScraperServer`: Main server implementation
- `RequestHandler`: Processes MCP requests
- `ResourceManager`: Manages available resources

### 2. Scraping Orchestrator

**Location**: `mcp_scraper/services/orchestrator.py`

The orchestrator coordinates all scraping operations and manages the workflow from job submission to completion.

**Responsibilities**:
- Job queue management
- Service coordination
- Workflow execution
- Progress tracking
- Error handling and recovery

**Key Features**:
- Async job processing
- Concurrent job execution
- Job lifecycle management
- Service health monitoring

### 3. Service Layer

#### URL Validation Service
**Location**: `mcp_scraper/services/url_validator.py`

Validates and categorizes incoming URLs before processing.

**Features**:
- URL format validation
- Accessibility checking
- E-commerce site detection
- Security validation

#### Platform Detection Service
**Location**: `mcp_scraper/services/platform_detector.py`

Identifies the e-commerce platform of target websites.

**Supported Platforms**:
- Shopify
- WooCommerce
- Magento
- PrestaShop
- OpenCart
- Custom/Unknown platforms

#### Web Scraping Engine
**Location**: `mcp_scraper/services/scraper.py`

Handles the actual web scraping using Playwright for robust, JavaScript-aware scraping.

**Features**:
- Playwright-based browser automation
- Anti-bot detection bypass
- Dynamic content handling
- Pagination support
- Concurrent page processing

#### AI Extraction Service
**Location**: `mcp_scraper/services/ai_extractor.py`

Uses LangChain and LLM integration for intelligent product attribute extraction.

**Features**:
- LangChain integration
- Multiple LLM provider support (OpenAI, Ollama)
- Dutch language processing
- Confidence scoring
- Fallback extraction methods

#### Export Service
**Location**: `mcp_scraper/services/exporter.py`

Handles data export in multiple formats with proper formatting and validation.

**Features**:
- CSV export with proper encoding
- Excel export with formatting
- Data validation and cleaning
- File management and cleanup

### 4. Infrastructure Layer

#### Monitoring System
**Location**: `mcp_scraper/utils/monitoring.py`

Provides comprehensive system and application monitoring.

**Features**:
- System metrics (CPU, memory, disk)
- Application metrics (jobs, performance)
- Health checks
- Real-time updates

#### Logging System
**Location**: `mcp_scraper/utils/logger.py`

Structured logging with multiple output formats and levels.

**Features**:
- Structured logging with structlog
- Multiple log levels
- File and console output
- JSON formatting for log aggregation

## Data Flow

### 1. Job Submission Flow

```
Client Request → MCP Server → Request Handler → Orchestrator
                                                     ↓
URL Validation ← Platform Detection ← Job Creation ←┘
      ↓
Job Queue → Worker Assignment → Scraping Engine
                                       ↓
AI Extraction ← Raw Data Collection ←┘
      ↓
Data Export ← Processed Data ← Job Completion
      ↓
Client Response ← File Storage ←┘
```

### 2. Real-time Updates Flow

```
Job Status Change → Monitoring System → WebSocket Broadcast
                                              ↓
Web Dashboard ← Client Notifications ←────────┘
```

## Concurrency Model

### Async/Await Pattern

The system uses Python's asyncio for handling concurrent operations:

```python
# Example from orchestrator
async def process_jobs(self):
    while True:
        job = await self.job_queue.get()
        asyncio.create_task(self.process_job(job))
```

### Worker Pool Management

- **Browser Pool**: Manages Playwright browser instances
- **Job Workers**: Concurrent job processing
- **AI Workers**: Parallel AI extraction tasks

### Resource Management

- Connection pooling for external services
- Memory management for large datasets
- File handle management for exports

## Configuration Architecture

### Environment-Based Configuration

The system uses a hierarchical configuration system:

1. **Default Values**: Built-in defaults
2. **Environment Variables**: Runtime configuration
3. **Config Files**: Optional file-based config
4. **Runtime Overrides**: Dynamic configuration changes

### Configuration Validation

Using Pydantic for configuration validation:

```python
class Config(BaseSettings):
    mcp_server_host: str = "localhost"
    mcp_server_port: int = 8000
    max_concurrent_jobs: int = 5
    
    class Config:
        env_file = ".env"
```

## Security Architecture

### Input Validation

- URL validation and sanitization
- Request parameter validation
- File upload restrictions

### Rate Limiting

- Per-IP rate limiting
- API endpoint throttling
- Resource usage limits

### Data Protection

- Secure file storage
- Temporary file cleanup
- Sensitive data masking in logs

## Scalability Considerations

### Horizontal Scaling

The architecture supports horizontal scaling through:

- **Stateless Services**: All services are stateless
- **External Job Queue**: Redis-based job queue
- **Shared Storage**: Network-attached storage for exports
- **Load Balancing**: Multiple server instances

### Vertical Scaling

- **Memory Optimization**: Efficient memory usage patterns
- **CPU Utilization**: Multi-core processing support
- **I/O Optimization**: Async I/O operations

### Performance Optimization

- **Caching**: Redis-based caching for frequently accessed data
- **Connection Pooling**: Reuse of database and HTTP connections
- **Lazy Loading**: On-demand resource loading
- **Batch Processing**: Efficient bulk operations

## Error Handling Strategy

### Error Categories

1. **Validation Errors**: Input validation failures
2. **Network Errors**: Connection and timeout issues
3. **Parsing Errors**: Data extraction failures
4. **System Errors**: Infrastructure failures

### Error Recovery

- **Retry Logic**: Automatic retry with exponential backoff
- **Circuit Breaker**: Prevent cascade failures
- **Graceful Degradation**: Fallback mechanisms
- **Error Reporting**: Comprehensive error logging

## Monitoring and Observability

### Metrics Collection

- **System Metrics**: CPU, memory, disk usage
- **Application Metrics**: Job success rates, processing times
- **Business Metrics**: Products scraped, export downloads

### Logging Strategy

- **Structured Logging**: JSON-formatted logs
- **Log Levels**: Appropriate log level usage
- **Log Aggregation**: Centralized log collection
- **Log Retention**: Configurable retention policies

### Health Checks

- **Service Health**: Individual service status
- **Dependency Health**: External service status
- **System Health**: Overall system status

## Testing Architecture

### Test Categories

1. **Unit Tests**: Individual component testing
2. **Integration Tests**: Service interaction testing
3. **End-to-End Tests**: Complete workflow testing
4. **Performance Tests**: Load and stress testing

### Test Infrastructure

- **Mocking**: External service mocking
- **Fixtures**: Reusable test data
- **Test Isolation**: Independent test execution
- **Coverage Reporting**: Code coverage analysis

## Deployment Architecture

### Container Strategy

- **Multi-stage Builds**: Optimized Docker images
- **Service Separation**: Individual service containers
- **Resource Limits**: Container resource constraints
- **Health Checks**: Container health monitoring

### Orchestration

- **Docker Compose**: Development and simple deployments
- **Kubernetes**: Production orchestration
- **Service Mesh**: Advanced networking and security

## Future Architecture Considerations

### Planned Enhancements

1. **Microservices Split**: Further service decomposition
2. **Event-Driven Architecture**: Event sourcing and CQRS
3. **API Gateway**: Centralized API management
4. **Service Discovery**: Dynamic service registration

### Technology Evolution

- **Database Integration**: Persistent data storage
- **Message Queues**: Advanced job processing
- **Machine Learning**: Enhanced AI capabilities
- **Real-time Processing**: Stream processing capabilities
