"""Main orchestrator service that coordinates all scraping operations."""

import asyncio
from datetime import datetime
from typing import List, Optional, Dict, Any
from urllib.parse import urlparse

from ..ai.models import ScrapingJob, ProductData, JobStatus
from ..services.url_validation import URLValidationService
from ..services.platform_detection import PlatformDetector
from ..services.scraping import ScrapingService
from ..ai.extractor import AttributeExtractor
from ..services.export import ExportService
from ..monitoring.logger import Logger
from ..monitoring.metrics import MetricsCollector
from ..monitoring.job_tracker import JobTracker
from ..utils.config import config


class ScrapingOrchestrator:
    """Main orchestrator for coordinating scraping operations."""
    
    def __init__(self):
        self.logger = Logger()
        
        # Initialize services
        self.url_validator = URLValidationService()
        self.platform_detector = PlatformDetector()
        self.scraping_service = ScrapingService()
        self.attribute_extractor = AttributeExtractor()
        self.export_service = ExportService()
        
        # Initialize monitoring
        self.metrics_collector = MetricsCollector()
        self.job_tracker = JobTracker()
        
        # Job queue and processing
        self.job_queue = asyncio.Queue()
        self.active_jobs = {}
        self.worker_tasks = []
        
        # Configuration
        self.max_concurrent_jobs = config.max_concurrent_jobs
        self.job_timeout = config.scraping_timeout
    
    async def initialize(self):
        """Initialize the orchestrator and all services."""
        try:
            self.logger.info("Initializing scraping orchestrator")
            
            # Initialize monitoring services
            await self.metrics_collector.initialize()
            await self.job_tracker.initialize()
            
            # Start worker tasks
            for i in range(self.max_concurrent_jobs):
                task = asyncio.create_task(self._worker(f"worker-{i}"))
                self.worker_tasks.append(task)
            
            self.logger.info("Scraping orchestrator initialized successfully")
            
        except Exception as e:
            self.logger.error("Failed to initialize orchestrator", error=str(e))
            raise
    
    async def cleanup(self):
        """Cleanup orchestrator and all services."""
        try:
            self.logger.info("Cleaning up scraping orchestrator")
            
            # Cancel worker tasks
            for task in self.worker_tasks:
                task.cancel()
            
            # Wait for tasks to complete
            if self.worker_tasks:
                await asyncio.gather(*self.worker_tasks, return_exceptions=True)
            
            # Cleanup monitoring services
            await self.metrics_collector.cleanup()
            await self.job_tracker.cleanup()
            
            self.logger.info("Scraping orchestrator cleaned up")
            
        except Exception as e:
            self.logger.error("Orchestrator cleanup failed", error=str(e))
    
    async def submit_scraping_job(self, url: str, max_products: int = 100, 
                                export_format: str = 'csv') -> str:
        """Submit a new scraping job."""
        try:
            # Validate URL
            if not await self.url_validator.validate_url(url):
                raise ValueError(f"Invalid or inaccessible URL: {url}")
            
            # Create job
            job = ScrapingJob(
                url=url,
                max_products=max_products,
                export_format=export_format,
                status=JobStatus.PENDING,
                created_at=datetime.now()
            )
            
            # Register job
            await self.job_tracker.create_job(job)
            await self.metrics_collector.record_job_start(job)
            
            # Add to queue
            await self.job_queue.put(job)
            
            self.logger.info("Scraping job submitted", 
                           job_id=job.job_id, 
                           url=url,
                           max_products=max_products)
            
            return job.job_id
            
        except Exception as e:
            self.logger.error("Failed to submit scraping job", url=url, error=str(e))
            raise
    
    async def get_job_status(self, job_id: str) -> Optional[ScrapingJob]:
        """Get the status of a scraping job."""
        return await self.job_tracker.get_job(job_id)
    
    async def list_jobs(self, status_filter: Optional[str] = None, 
                       limit: int = 20) -> List[ScrapingJob]:
        """List scraping jobs with optional filtering."""
        return await self.job_tracker.list_jobs(status_filter, limit)
    
    async def cancel_job(self, job_id: str) -> bool:
        """Cancel a running job."""
        return await self.job_tracker.cancel_job(job_id)
    
    async def retry_job(self, job_id: str) -> bool:
        """Retry a failed job."""
        return await self.job_tracker.retry_job(job_id)
    
    async def get_metrics(self, metric_type: str = "all") -> Dict[str, Any]:
        """Get system metrics."""
        return await self.metrics_collector.get_metrics(metric_type)
    
    async def export_job_results(self, job_id: str, format: str = 'csv') -> str:
        """Export job results to specified format."""
        job = await self.job_tracker.get_job(job_id)
        if not job:
            raise ValueError(f"Job not found: {job_id}")
        
        if job.status != JobStatus.COMPLETED:
            raise ValueError(f"Job not completed: {job_id}")
        
        return await self.export_service.export_job_data(job, format)
    
    async def _worker(self, worker_name: str):
        """Worker task for processing scraping jobs."""
        self.logger.info("Worker started", worker=worker_name)
        
        while True:
            try:
                # Get job from queue
                job = await self.job_queue.get()
                
                if job is None:  # Shutdown signal
                    break
                
                # Process job
                await self._process_job(job, worker_name)
                
                # Mark task as done
                self.job_queue.task_done()
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error("Worker error", worker=worker_name, error=str(e))
                await asyncio.sleep(1)  # Brief pause before continuing
        
        self.logger.info("Worker stopped", worker=worker_name)
    
    async def _process_job(self, job: ScrapingJob, worker_name: str):
        """Process a single scraping job."""
        try:
            self.logger.info("Processing job", 
                           job_id=job.job_id, 
                           worker=worker_name,
                           url=str(job.url))
            
            # Update job status
            job.status = JobStatus.RUNNING
            job.started_at = datetime.now()
            await self.job_tracker.update_job(job)
            
            # Store in active jobs
            self.active_jobs[job.job_id] = job
            
            # Step 1: Scrape products
            products = await self._scrape_products(job)
            
            # Step 2: Extract attributes with AI
            enhanced_products = await self._enhance_products(job, products)
            
            # Step 3: Export results
            export_path = await self._export_results(job, enhanced_products)
            
            # Update job completion
            job.status = JobStatus.COMPLETED
            job.completed_at = datetime.now()
            job.products = enhanced_products
            job.products_found = len(products)
            job.products_extracted = len(enhanced_products)
            job.export_files.append({
                'format': job.export_format,
                'path': export_path,
                'created_at': datetime.now()
            })
            
            await self.job_tracker.update_job(job)
            await self.metrics_collector.record_job_completion(job)
            
            self.logger.info("Job completed successfully", 
                           job_id=job.job_id,
                           products_found=len(products),
                           products_extracted=len(enhanced_products))
            
        except Exception as e:
            # Handle job failure
            job.status = JobStatus.FAILED
            job.completed_at = datetime.now()
            job.error_message = str(e)
            
            await self.job_tracker.update_job(job)
            await self.metrics_collector.record_job_failure(job, str(e))
            
            self.logger.error("Job failed", 
                            job_id=job.job_id, 
                            error=str(e))
        
        finally:
            # Remove from active jobs
            self.active_jobs.pop(job.job_id, None)
    
    async def _scrape_products(self, job: ScrapingJob) -> List[ProductData]:
        """Scrape products from the URL."""
        try:
            start_time = datetime.now()
            
            # Perform scraping
            products = await self.scraping_service.scrape_products(
                str(job.url), 
                job.max_products
            )
            
            # Record performance metrics
            duration = (datetime.now() - start_time).total_seconds()
            await self.metrics_collector.record_performance(
                "scraping", 
                duration
            )
            
            return products
            
        except Exception as e:
            self.logger.error("Product scraping failed", 
                            job_id=job.job_id, 
                            url=str(job.url), 
                            error=str(e))
            raise
    
    async def _enhance_products(self, job: ScrapingJob, products: List[ProductData]) -> List[ProductData]:
        """Enhance products with AI attribute extraction."""
        try:
            enhanced_products = []
            
            for i, product in enumerate(products):
                try:
                    # For now, we'll use the basic product data
                    # In a full implementation, we would re-fetch the product page
                    # and run AI extraction on the full HTML content
                    enhanced_products.append(product)
                    
                    # Add small delay to avoid overwhelming the system
                    if i % 10 == 0:
                        await asyncio.sleep(0.1)
                        
                except Exception as e:
                    self.logger.warning("Product enhancement failed", 
                                      job_id=job.job_id,
                                      product_index=i,
                                      error=str(e))
                    # Include original product even if enhancement fails
                    enhanced_products.append(product)
            
            return enhanced_products
            
        except Exception as e:
            self.logger.error("Product enhancement failed", 
                            job_id=job.job_id, 
                            error=str(e))
            # Return original products if enhancement fails
            return products
    
    async def _export_results(self, job: ScrapingJob, products: List[ProductData]) -> str:
        """Export job results."""
        try:
            # Update job with products
            job.products = products
            
            # Export to specified format
            export_path = await self.export_service.export_job_data(
                job, 
                job.export_format
            )
            
            return export_path
            
        except Exception as e:
            self.logger.error("Export failed", 
                            job_id=job.job_id, 
                            format=job.export_format,
                            error=str(e))
            raise
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get overall system status."""
        try:
            # Get job statistics
            job_stats = await self.job_tracker.get_job_statistics()
            
            # Get metrics
            metrics = await self.metrics_collector.get_metrics()
            
            # Get active jobs
            active_jobs = list(self.active_jobs.keys())
            
            # Get queue size
            queue_size = self.job_queue.qsize()
            
            return {
                'status': 'running',
                'active_jobs': active_jobs,
                'queue_size': queue_size,
                'worker_count': len(self.worker_tasks),
                'job_statistics': job_stats,
                'metrics': metrics,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error("Failed to get system status", error=str(e))
            return {
                'status': 'error',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
