# Deployment Guide

This guide covers deploying the MCP E-commerce Scraper to production environments.

## Deployment Options

### 1. Docker Deployment (Recommended)

#### Single Container Deployment

1. **Build Docker Image**
   ```bash
   docker build -t mcp-scraper:latest .
   ```

2. **Run Container**
   ```bash
   docker run -d \
     --name mcp-scraper \
     -p 8000:8000 \
     -p 8080:8080 \
     -v $(pwd)/data:/app/data \
     -v $(pwd)/exports:/app/exports \
     -v $(pwd)/logs:/app/logs \
     --env-file .env.production \
     mcp-scraper:latest
   ```

#### Docker Compose Deployment

1. **Create docker-compose.yml**
   ```yaml
   version: '3.8'
   
   services:
     mcp-scraper:
       build: .
       ports:
         - "8000:8000"
         - "8080:8080"
       volumes:
         - ./data:/app/data
         - ./exports:/app/exports
         - ./logs:/app/logs
         - ./config:/app/config
       env_file:
         - .env.production
       restart: unless-stopped
       healthcheck:
         test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
         interval: 30s
         timeout: 10s
         retries: 3
   
     redis:
       image: redis:7-alpine
       ports:
         - "6379:6379"
       volumes:
         - redis_data:/data
       restart: unless-stopped
   
   volumes:
     redis_data:
   ```

2. **Deploy with Docker Compose**
   ```bash
   docker-compose up -d
   ```

### 2. Kubernetes Deployment

#### Kubernetes Manifests

1. **Deployment Manifest (k8s/deployment.yaml)**
   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: mcp-scraper
     labels:
       app: mcp-scraper
   spec:
     replicas: 3
     selector:
       matchLabels:
         app: mcp-scraper
     template:
       metadata:
         labels:
           app: mcp-scraper
       spec:
         containers:
         - name: mcp-scraper
           image: mcp-scraper:latest
           ports:
           - containerPort: 8000
           - containerPort: 8080
           env:
           - name: MCP_SERVER_HOST
             value: "0.0.0.0"
           - name: REDIS_URL
             value: "redis://redis-service:6379/0"
           volumeMounts:
           - name: data-volume
             mountPath: /app/data
           - name: exports-volume
             mountPath: /app/exports
           resources:
             requests:
               memory: "1Gi"
               cpu: "500m"
             limits:
               memory: "4Gi"
               cpu: "2"
         volumes:
         - name: data-volume
           persistentVolumeClaim:
             claimName: mcp-scraper-data
         - name: exports-volume
           persistentVolumeClaim:
             claimName: mcp-scraper-exports
   ```

2. **Service Manifest (k8s/service.yaml)**
   ```yaml
   apiVersion: v1
   kind: Service
   metadata:
     name: mcp-scraper-service
   spec:
     selector:
       app: mcp-scraper
     ports:
     - name: mcp-server
       port: 8000
       targetPort: 8000
     - name: web-dashboard
       port: 8080
       targetPort: 8080
     type: LoadBalancer
   ```

3. **Deploy to Kubernetes**
   ```bash
   kubectl apply -f k8s/
   ```

### 3. Cloud Platform Deployment

#### AWS ECS Deployment

1. **Task Definition**
   ```json
   {
     "family": "mcp-scraper",
     "networkMode": "awsvpc",
     "requiresCompatibilities": ["FARGATE"],
     "cpu": "1024",
     "memory": "4096",
     "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
     "containerDefinitions": [
       {
         "name": "mcp-scraper",
         "image": "your-account.dkr.ecr.region.amazonaws.com/mcp-scraper:latest",
         "portMappings": [
           {"containerPort": 8000, "protocol": "tcp"},
           {"containerPort": 8080, "protocol": "tcp"}
         ],
         "environment": [
           {"name": "MCP_SERVER_HOST", "value": "0.0.0.0"},
           {"name": "REDIS_URL", "value": "redis://elasticache-endpoint:6379/0"}
         ],
         "logConfiguration": {
           "logDriver": "awslogs",
           "options": {
             "awslogs-group": "/ecs/mcp-scraper",
             "awslogs-region": "us-west-2",
             "awslogs-stream-prefix": "ecs"
           }
         }
       }
     ]
   }
   ```

#### Google Cloud Run Deployment

1. **Deploy to Cloud Run**
   ```bash
   # Build and push image
   gcloud builds submit --tag gcr.io/PROJECT_ID/mcp-scraper
   
   # Deploy to Cloud Run
   gcloud run deploy mcp-scraper \
     --image gcr.io/PROJECT_ID/mcp-scraper \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --port 8000 \
     --memory 4Gi \
     --cpu 2 \
     --max-instances 10
   ```

#### Azure Container Instances

1. **Deploy to ACI**
   ```bash
   az container create \
     --resource-group myResourceGroup \
     --name mcp-scraper \
     --image myregistry.azurecr.io/mcp-scraper:latest \
     --cpu 2 \
     --memory 4 \
     --ports 8000 8080 \
     --environment-variables \
       MCP_SERVER_HOST=0.0.0.0 \
       REDIS_URL=redis://redis-cache:6379/0
   ```

### 4. Traditional Server Deployment

#### Systemd Service

1. **Create Service File (/etc/systemd/system/mcp-scraper.service)**
   ```ini
   [Unit]
   Description=MCP E-commerce Scraper
   After=network.target
   
   [Service]
   Type=simple
   User=mcp-scraper
   Group=mcp-scraper
   WorkingDirectory=/opt/mcp-scraper
   Environment=PATH=/opt/mcp-scraper/venv/bin
   ExecStart=/opt/mcp-scraper/venv/bin/python -m mcp_scraper.server.main
   ExecReload=/bin/kill -HUP $MAINPID
   Restart=always
   RestartSec=10
   
   [Install]
   WantedBy=multi-user.target
   ```

2. **Enable and Start Service**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable mcp-scraper
   sudo systemctl start mcp-scraper
   ```

#### Nginx Reverse Proxy

1. **Nginx Configuration (/etc/nginx/sites-available/mcp-scraper)**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       # MCP Server
       location /mcp/ {
           proxy_pass http://localhost:8000/;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
       
       # Web Dashboard
       location / {
           proxy_pass http://localhost:8080/;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
           
           # WebSocket support
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
       }
   }
   ```

## Production Configuration

### Environment Variables

Create `.env.production`:

```bash
# Production settings
DEBUG=false
LOG_LEVEL=INFO
ENVIRONMENT=production

# Server configuration
MCP_SERVER_HOST=0.0.0.0
MCP_SERVER_PORT=8000
WEB_DASHBOARD_HOST=0.0.0.0
WEB_DASHBOARD_PORT=8080

# Performance settings
MAX_CONCURRENT_JOBS=10
BROWSER_POOL_SIZE=5
SCRAPING_TIMEOUT=600

# Security settings
ENABLE_RATE_LIMITING=true
ENABLE_SECURITY_HEADERS=true
DASHBOARD_SECRET_KEY=your-production-secret-key

# External services
REDIS_URL=redis://redis:6379/0
OPENAI_API_KEY=your-production-openai-key

# Monitoring
ENABLE_METRICS=true
ENABLE_PERFORMANCE_MONITORING=true
```

### Security Considerations

#### SSL/TLS Configuration

1. **Let's Encrypt with Certbot**
   ```bash
   sudo certbot --nginx -d your-domain.com
   ```

2. **SSL Nginx Configuration**
   ```nginx
   server {
       listen 443 ssl http2;
       server_name your-domain.com;
       
       ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
       ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
       
       # SSL configuration
       ssl_protocols TLSv1.2 TLSv1.3;
       ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
       ssl_prefer_server_ciphers off;
       
       # Security headers
       add_header Strict-Transport-Security "max-age=63072000" always;
       add_header X-Frame-Options DENY;
       add_header X-Content-Type-Options nosniff;
       add_header X-XSS-Protection "1; mode=block";
   }
   ```

#### Firewall Configuration

```bash
# UFW firewall rules
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw deny 8000/tcp  # Block direct access to MCP server
sudo ufw deny 8080/tcp  # Block direct access to dashboard
sudo ufw enable
```

### Monitoring and Logging

#### Log Aggregation

1. **ELK Stack Configuration**
   ```yaml
   # docker-compose.monitoring.yml
   version: '3.8'
   
   services:
     elasticsearch:
       image: docker.elastic.co/elasticsearch/elasticsearch:8.8.0
       environment:
         - discovery.type=single-node
         - xpack.security.enabled=false
       volumes:
         - elasticsearch_data:/usr/share/elasticsearch/data
   
     logstash:
       image: docker.elastic.co/logstash/logstash:8.8.0
       volumes:
         - ./logstash.conf:/usr/share/logstash/pipeline/logstash.conf
   
     kibana:
       image: docker.elastic.co/kibana/kibana:8.8.0
       ports:
         - "5601:5601"
       environment:
         - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
   ```

#### Prometheus Monitoring

1. **Prometheus Configuration**
   ```yaml
   # prometheus.yml
   global:
     scrape_interval: 15s
   
   scrape_configs:
     - job_name: 'mcp-scraper'
       static_configs:
         - targets: ['localhost:8000']
       metrics_path: '/metrics'
   ```

### Backup and Recovery

#### Data Backup Strategy

1. **Automated Backup Script**
   ```bash
   #!/bin/bash
   # backup.sh
   
   BACKUP_DIR="/backups/mcp-scraper"
   DATE=$(date +%Y%m%d_%H%M%S)
   
   # Create backup directory
   mkdir -p "$BACKUP_DIR/$DATE"
   
   # Backup data directories
   tar -czf "$BACKUP_DIR/$DATE/data.tar.gz" /opt/mcp-scraper/data
   tar -czf "$BACKUP_DIR/$DATE/exports.tar.gz" /opt/mcp-scraper/exports
   tar -czf "$BACKUP_DIR/$DATE/logs.tar.gz" /opt/mcp-scraper/logs
   
   # Backup configuration
   cp /opt/mcp-scraper/.env.production "$BACKUP_DIR/$DATE/"
   
   # Clean old backups (keep 30 days)
   find "$BACKUP_DIR" -type d -mtime +30 -exec rm -rf {} \;
   ```

2. **Cron Job for Automated Backups**
   ```bash
   # Add to crontab
   0 2 * * * /opt/mcp-scraper/scripts/backup.sh
   ```

### Health Checks and Monitoring

#### Health Check Endpoint

The application provides health check endpoints:

- **MCP Server**: `GET /health`
- **Web Dashboard**: `GET /api/health`

#### Monitoring Script

```bash
#!/bin/bash
# health_check.sh

MCP_URL="http://localhost:8000/health"
DASHBOARD_URL="http://localhost:8080/api/health"

# Check MCP server
if curl -f "$MCP_URL" > /dev/null 2>&1; then
    echo "✅ MCP Server is healthy"
else
    echo "❌ MCP Server is down"
    # Restart service
    sudo systemctl restart mcp-scraper
fi

# Check dashboard
if curl -f "$DASHBOARD_URL" > /dev/null 2>&1; then
    echo "✅ Dashboard is healthy"
else
    echo "❌ Dashboard is down"
fi
```

### Scaling Considerations

#### Horizontal Scaling

1. **Load Balancer Configuration**
   ```nginx
   upstream mcp_servers {
       server mcp-scraper-1:8000;
       server mcp-scraper-2:8000;
       server mcp-scraper-3:8000;
   }
   
   server {
       location /mcp/ {
           proxy_pass http://mcp_servers;
       }
   }
   ```

2. **Shared Storage**
   - Use shared file systems (NFS, EFS, etc.) for exports
   - Use Redis for shared caching and job queues
   - Use external database for job tracking

#### Vertical Scaling

- **CPU**: Increase for better concurrent processing
- **Memory**: Increase for larger browser pools and caching
- **Storage**: Increase for export files and logs

### Troubleshooting Production Issues

#### Common Production Issues

1. **High Memory Usage**
   ```bash
   # Monitor memory usage
   docker stats mcp-scraper
   
   # Adjust memory limits
   docker update --memory 8g mcp-scraper
   ```

2. **Browser Process Issues**
   ```bash
   # Check browser processes
   ps aux | grep chromium
   
   # Kill zombie processes
   pkill -f chromium
   ```

3. **Disk Space Issues**
   ```bash
   # Check disk usage
   df -h
   
   # Clean old exports
   find /opt/mcp-scraper/exports -mtime +7 -delete
   ```

### Maintenance

#### Regular Maintenance Tasks

1. **Log Rotation**
   ```bash
   # Configure logrotate
   sudo nano /etc/logrotate.d/mcp-scraper
   ```

2. **System Updates**
   ```bash
   # Update system packages
   sudo apt update && sudo apt upgrade
   
   # Update Python dependencies
   pip install --upgrade -r requirements.txt
   ```

3. **Performance Monitoring**
   ```bash
   # Monitor system resources
   htop
   iotop
   nethogs
   ```

## Next Steps

After deployment:

1. **Monitor System Health**: Set up monitoring and alerting
2. **Test Functionality**: Run end-to-end tests
3. **Performance Tuning**: Optimize based on usage patterns
4. **Security Audit**: Regular security reviews
5. **Backup Verification**: Test backup and recovery procedures
