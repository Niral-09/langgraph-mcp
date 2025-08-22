"""Structured logging service."""

import json
import logging
import sys
from datetime import datetime
from typing import Any, Dict, Optional
from pathlib import Path

import structlog
from structlog.stdlib import LoggerFactory

from ..utils.config import config


class Logger:
    """Structured logger for MCP Scraper."""
    
    def __init__(self, name: str = "mcp_scraper"):
        self.name = name
        self._setup_logging()
        self.logger = structlog.get_logger(name)
    
    def _setup_logging(self):
        """Setup structured logging configuration."""
        
        # Configure standard library logging
        logging.basicConfig(
            format="%(message)s",
            stream=sys.stdout,
            level=getattr(logging, config.log_level.upper())
        )
        
        # Configure structlog
        structlog.configure(
            processors=[
                structlog.stdlib.filter_by_level,
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.stdlib.PositionalArgumentsFormatter(),
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                structlog.processors.UnicodeDecoder(),
                self._json_serializer if not config.debug else structlog.dev.ConsoleRenderer()
            ],
            context_class=dict,
            logger_factory=LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )
    
    def _json_serializer(self, logger, method_name, event_dict):
        """Custom JSON serializer for log events."""
        return json.dumps(event_dict, default=str, ensure_ascii=False)
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        self.logger.debug(message, **kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        self.logger.info(message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        self.logger.warning(message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message."""
        self.logger.error(message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message."""
        self.logger.critical(message, **kwargs)
    
    def log_request(self, method: str, url: str, status_code: int, 
                   duration: float, **kwargs):
        """Log HTTP request."""
        self.info(
            "HTTP request",
            method=method,
            url=url,
            status_code=status_code,
            duration_ms=round(duration * 1000, 2),
            **kwargs
        )
    
    def log_job_start(self, job_id: str, url: str, **kwargs):
        """Log job start."""
        self.info(
            "Job started",
            job_id=job_id,
            url=url,
            **kwargs
        )
    
    def log_job_complete(self, job_id: str, products_found: int, 
                        duration: float, **kwargs):
        """Log job completion."""
        self.info(
            "Job completed",
            job_id=job_id,
            products_found=products_found,
            duration_seconds=round(duration, 2),
            **kwargs
        )
    
    def log_job_error(self, job_id: str, error: str, **kwargs):
        """Log job error."""
        self.error(
            "Job failed",
            job_id=job_id,
            error=error,
            **kwargs
        )
    
    def log_extraction(self, url: str, products_extracted: int, 
                      confidence_avg: float, **kwargs):
        """Log product extraction."""
        self.info(
            "Products extracted",
            url=url,
            products_extracted=products_extracted,
            confidence_avg=round(confidence_avg, 3),
            **kwargs
        )
    
    def log_platform_detection(self, url: str, platform: str, 
                             confidence: float, **kwargs):
        """Log platform detection."""
        self.info(
            "Platform detected",
            url=url,
            platform=platform,
            confidence=round(confidence, 3),
            **kwargs
        )
    
    def log_export(self, job_id: str, format: str, filename: str, 
                  records: int, **kwargs):
        """Log data export."""
        self.info(
            "Data exported",
            job_id=job_id,
            format=format,
            filename=filename,
            records=records,
            **kwargs
        )
    
    def log_performance(self, operation: str, duration: float, 
                       memory_usage: Optional[float] = None, **kwargs):
        """Log performance metrics."""
        log_data = {
            "operation": operation,
            "duration_seconds": round(duration, 3),
            **kwargs
        }
        
        if memory_usage is not None:
            log_data["memory_mb"] = round(memory_usage, 2)
        
        self.info("Performance metric", **log_data)
    
    def log_rate_limit(self, url: str, delay: float, **kwargs):
        """Log rate limiting."""
        self.info(
            "Rate limit applied",
            url=url,
            delay_seconds=delay,
            **kwargs
        )
    
    def log_retry(self, operation: str, attempt: int, max_attempts: int, 
                 error: str, **kwargs):
        """Log retry attempt."""
        self.warning(
            "Retry attempt",
            operation=operation,
            attempt=attempt,
            max_attempts=max_attempts,
            error=error,
            **kwargs
        )
    
    def log_cache_hit(self, key: str, **kwargs):
        """Log cache hit."""
        self.debug(
            "Cache hit",
            cache_key=key,
            **kwargs
        )
    
    def log_cache_miss(self, key: str, **kwargs):
        """Log cache miss."""
        self.debug(
            "Cache miss",
            cache_key=key,
            **kwargs
        )
    
    def log_validation_error(self, url: str, error: str, **kwargs):
        """Log validation error."""
        self.warning(
            "Validation failed",
            url=url,
            error=error,
            **kwargs
        )
    
    def log_ai_extraction(self, text_length: int, attributes_found: int, 
                         confidence: float, model: str, **kwargs):
        """Log AI attribute extraction."""
        self.info(
            "AI extraction completed",
            text_length=text_length,
            attributes_found=attributes_found,
            confidence=round(confidence, 3),
            model=model,
            **kwargs
        )
    
    def log_resource_usage(self, cpu_percent: float, memory_mb: float, 
                          disk_usage_mb: float, **kwargs):
        """Log system resource usage."""
        self.info(
            "Resource usage",
            cpu_percent=round(cpu_percent, 1),
            memory_mb=round(memory_mb, 1),
            disk_usage_mb=round(disk_usage_mb, 1),
            **kwargs
        )
    
    def log_security_event(self, event_type: str, source_ip: str, 
                          details: str, **kwargs):
        """Log security-related events."""
        self.warning(
            "Security event",
            event_type=event_type,
            source_ip=source_ip,
            details=details,
            **kwargs
        )
    
    def get_log_context(self) -> Dict[str, Any]:
        """Get current logging context."""
        return {
            "timestamp": datetime.now().isoformat(),
            "logger_name": self.name,
            "log_level": config.log_level,
            "debug_mode": config.debug
        }
