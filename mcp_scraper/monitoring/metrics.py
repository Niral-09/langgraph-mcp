"""Metrics collection and monitoring service."""

import time
import psutil
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from collections import defaultdict, deque
import asyncio

from ..ai.models import ScrapingJob
from ..utils.config import config
from .logger import Logger


class MetricsCollector:
    """Collects and manages performance metrics."""
    
    def __init__(self):
        self.logger = Logger()
        self.start_time = datetime.now()
        
        # Metrics storage
        self.job_metrics = defaultdict(list)
        self.performance_metrics = defaultdict(deque)
        self.error_metrics = defaultdict(int)
        self.request_metrics = deque(maxlen=1000)
        
        # Counters
        self.total_jobs = 0
        self.successful_jobs = 0
        self.failed_jobs = 0
        self.total_products_extracted = 0
        
        # Performance tracking
        self.response_times = deque(maxlen=100)
        self.memory_usage = deque(maxlen=100)
        self.cpu_usage = deque(maxlen=100)
        
        # Background monitoring task
        self._monitoring_task = None
    
    async def initialize(self):
        """Initialize metrics collection."""
        self.logger.info("Initializing metrics collector")
        
        # Start background monitoring
        self._monitoring_task = asyncio.create_task(self._background_monitoring())
    
    async def cleanup(self):
        """Cleanup metrics collection."""
        if self._monitoring_task:
            self._monitoring_task.cancel()
            try:
                await self._monitoring_task
            except asyncio.CancelledError:
                pass
        
        self.logger.info("Metrics collector cleaned up")
    
    async def record_job_start(self, job: ScrapingJob):
        """Record job start metrics."""
        self.total_jobs += 1
        
        self.job_metrics[job.job_id] = {
            'start_time': datetime.now(),
            'url': str(job.url),
            'status': 'running'
        }
        
        self.logger.log_job_start(job.job_id, str(job.url))
    
    async def record_job_completion(self, job: ScrapingJob):
        """Record job completion metrics."""
        self.successful_jobs += 1
        self.total_products_extracted += job.products_extracted
        
        if job.job_id in self.job_metrics:
            start_time = self.job_metrics[job.job_id]['start_time']
            duration = (datetime.now() - start_time).total_seconds()
            
            self.job_metrics[job.job_id].update({
                'end_time': datetime.now(),
                'duration': duration,
                'status': 'completed',
                'products_found': job.products_found,
                'products_extracted': job.products_extracted
            })
            
            self.response_times.append(duration)
            
            self.logger.log_job_complete(
                job.job_id, 
                job.products_found, 
                duration
            )
    
    async def record_job_failure(self, job: ScrapingJob, error: str):
        """Record job failure metrics."""
        self.failed_jobs += 1
        self.error_metrics[error] += 1
        
        if job.job_id in self.job_metrics:
            start_time = self.job_metrics[job.job_id]['start_time']
            duration = (datetime.now() - start_time).total_seconds()
            
            self.job_metrics[job.job_id].update({
                'end_time': datetime.now(),
                'duration': duration,
                'status': 'failed',
                'error': error
            })
        
        self.logger.log_job_error(job.job_id, error)
    
    async def record_request(self, method: str, url: str, status_code: int, duration: float):
        """Record HTTP request metrics."""
        self.request_metrics.append({
            'timestamp': datetime.now(),
            'method': method,
            'url': url,
            'status_code': status_code,
            'duration': duration
        })
        
        self.logger.log_request(method, url, status_code, duration)
    
    async def record_extraction(self, url: str, products_count: int, avg_confidence: float):
        """Record product extraction metrics."""
        self.logger.log_extraction(url, products_count, avg_confidence)
    
    async def record_performance(self, operation: str, duration: float, memory_usage: Optional[float] = None):
        """Record performance metrics."""
        self.performance_metrics[operation].append({
            'timestamp': datetime.now(),
            'duration': duration,
            'memory_usage': memory_usage
        })
        
        self.logger.log_performance(operation, duration, memory_usage)
    
    async def get_metrics(self, metric_type: str = "all") -> Dict[str, Any]:
        """Get collected metrics."""
        now = datetime.now()
        uptime = (now - self.start_time).total_seconds()
        
        metrics = {
            'timestamp': now.isoformat(),
            'uptime_seconds': uptime
        }
        
        if metric_type in ["all", "jobs"]:
            metrics['jobs'] = await self._get_job_metrics()
        
        if metric_type in ["all", "performance"]:
            metrics['performance'] = await self._get_performance_metrics()
        
        if metric_type in ["all", "errors"]:
            metrics['errors'] = await self._get_error_metrics()
        
        if metric_type in ["all", "system"]:
            metrics['system'] = await self._get_system_metrics()
        
        return metrics
    
    async def _get_job_metrics(self) -> Dict[str, Any]:
        """Get job-related metrics."""
        success_rate = (self.successful_jobs / self.total_jobs * 100) if self.total_jobs > 0 else 0
        
        # Calculate average response time
        avg_response_time = sum(self.response_times) / len(self.response_times) if self.response_times else 0
        
        # Recent jobs (last 24 hours)
        recent_jobs = []
        cutoff = datetime.now() - timedelta(hours=24)
        
        for job_id, metrics in self.job_metrics.items():
            if metrics['start_time'] > cutoff:
                recent_jobs.append(metrics)
        
        return {
            'total_jobs': self.total_jobs,
            'successful_jobs': self.successful_jobs,
            'failed_jobs': self.failed_jobs,
            'success_rate_percent': round(success_rate, 2),
            'total_products_extracted': self.total_products_extracted,
            'average_response_time_seconds': round(avg_response_time, 2),
            'recent_jobs_24h': len(recent_jobs),
            'jobs_per_hour': round(len(recent_jobs) / 24, 2) if recent_jobs else 0
        }
    
    async def _get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics."""
        # Calculate percentiles for response times
        sorted_times = sorted(self.response_times) if self.response_times else [0]
        
        def percentile(data, p):
            if not data:
                return 0
            k = (len(data) - 1) * p / 100
            f = int(k)
            c = k - f
            if f == len(data) - 1:
                return data[f]
            return data[f] * (1 - c) + data[f + 1] * c
        
        return {
            'response_time_p50': round(percentile(sorted_times, 50), 2),
            'response_time_p95': round(percentile(sorted_times, 95), 2),
            'response_time_p99': round(percentile(sorted_times, 99), 2),
            'average_memory_mb': round(sum(self.memory_usage) / len(self.memory_usage), 2) if self.memory_usage else 0,
            'average_cpu_percent': round(sum(self.cpu_usage) / len(self.cpu_usage), 2) if self.cpu_usage else 0,
            'requests_per_minute': self._calculate_requests_per_minute()
        }
    
    async def _get_error_metrics(self) -> Dict[str, Any]:
        """Get error metrics."""
        total_errors = sum(self.error_metrics.values())
        error_rate = (total_errors / self.total_jobs * 100) if self.total_jobs > 0 else 0
        
        # Top errors
        top_errors = sorted(self.error_metrics.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            'total_errors': total_errors,
            'error_rate_percent': round(error_rate, 2),
            'top_errors': [{'error': error, 'count': count} for error, count in top_errors],
            'unique_error_types': len(self.error_metrics)
        }
    
    async def _get_system_metrics(self) -> Dict[str, Any]:
        """Get system resource metrics."""
        try:
            # Current system metrics
            cpu_percent = psutil.cpu_percent()
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                'cpu_percent': cpu_percent,
                'memory_total_mb': round(memory.total / 1024 / 1024, 2),
                'memory_used_mb': round(memory.used / 1024 / 1024, 2),
                'memory_percent': memory.percent,
                'disk_total_gb': round(disk.total / 1024 / 1024 / 1024, 2),
                'disk_used_gb': round(disk.used / 1024 / 1024 / 1024, 2),
                'disk_percent': round(disk.used / disk.total * 100, 2)
            }
        
        except Exception as e:
            self.logger.error("Failed to get system metrics", error=str(e))
            return {}
    
    def _calculate_requests_per_minute(self) -> float:
        """Calculate requests per minute."""
        if not self.request_metrics:
            return 0.0
        
        now = datetime.now()
        one_minute_ago = now - timedelta(minutes=1)
        
        recent_requests = [
            req for req in self.request_metrics 
            if req['timestamp'] > one_minute_ago
        ]
        
        return len(recent_requests)
    
    async def _background_monitoring(self):
        """Background task for continuous monitoring."""
        while True:
            try:
                # Collect system metrics
                cpu_percent = psutil.cpu_percent()
                memory = psutil.virtual_memory()
                
                self.cpu_usage.append(cpu_percent)
                self.memory_usage.append(memory.used / 1024 / 1024)  # MB
                
                # Log resource usage periodically
                if len(self.cpu_usage) % 60 == 0:  # Every 60 iterations (5 minutes)
                    disk = psutil.disk_usage('/')
                    self.logger.log_resource_usage(
                        cpu_percent,
                        memory.used / 1024 / 1024,
                        disk.used / 1024 / 1024
                    )
                
                await asyncio.sleep(5)  # Collect metrics every 5 seconds
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error("Background monitoring error", error=str(e))
                await asyncio.sleep(10)
