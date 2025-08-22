"""Job tracking and management service."""

import asyncio
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path

from ..ai.models import ScrapingJob
from ..utils.config import config
from .logger import Logger


class JobTracker:
    """Tracks and manages scraping jobs."""
    
    def __init__(self):
        self.logger = Logger()
        self.jobs: Dict[str, ScrapingJob] = {}
        self.job_history: List[ScrapingJob] = []
        self.storage_file = Path(config.export_dir) / "jobs.json"
        
        # Job cleanup settings
        self.max_jobs_in_memory = 1000
        self.job_retention_days = config.export_retention_days
    
    async def initialize(self):
        """Initialize job tracker."""
        self.logger.info("Initializing job tracker")
        
        # Load existing jobs from storage
        await self._load_jobs()
        
        # Start cleanup task
        asyncio.create_task(self._cleanup_task())
    
    async def cleanup(self):
        """Cleanup job tracker."""
        # Save jobs to storage
        await self._save_jobs()
        self.logger.info("Job tracker cleaned up")
    
    async def create_job(self, job: ScrapingJob) -> str:
        """Create a new scraping job."""
        self.jobs[job.job_id] = job
        
        self.logger.info("Job created", 
                        job_id=job.job_id, 
                        url=str(job.url))
        
        # Save to storage
        await self._save_jobs()
        
        return job.job_id
    
    async def get_job(self, job_id: str) -> Optional[ScrapingJob]:
        """Get job by ID."""
        return self.jobs.get(job_id)
    
    async def update_job(self, job: ScrapingJob):
        """Update existing job."""
        if job.job_id in self.jobs:
            self.jobs[job.job_id] = job
            
            self.logger.info("Job updated", 
                           job_id=job.job_id, 
                           status=job.status)
            
            # Move completed/failed jobs to history
            if job.status in ['completed', 'failed']:
                self.job_history.append(job)
                
                # Keep only recent jobs in active memory
                if len(self.jobs) > self.max_jobs_in_memory:
                    await self._archive_old_jobs()
            
            # Save to storage
            await self._save_jobs()
    
    async def list_jobs(self, status_filter: Optional[str] = None, 
                       limit: int = 20) -> List[ScrapingJob]:
        """List jobs with optional filtering."""
        jobs = list(self.jobs.values())
        
        # Add recent history
        jobs.extend(self.job_history[-100:])  # Last 100 historical jobs
        
        # Filter by status
        if status_filter:
            jobs = [job for job in jobs if job.status == status_filter]
        
        # Sort by creation time (newest first)
        jobs.sort(key=lambda x: x.created_at, reverse=True)
        
        return jobs[:limit]
    
    async def get_job_statistics(self) -> Dict[str, any]:
        """Get job statistics."""
        all_jobs = list(self.jobs.values()) + self.job_history
        
        total_jobs = len(all_jobs)
        if total_jobs == 0:
            return {
                'total_jobs': 0,
                'pending_jobs': 0,
                'running_jobs': 0,
                'completed_jobs': 0,
                'failed_jobs': 0,
                'success_rate': 0.0,
                'average_duration': 0.0,
                'total_products_extracted': 0
            }
        
        # Count by status
        status_counts = {}
        total_duration = 0
        duration_count = 0
        total_products = 0
        
        for job in all_jobs:
            status_counts[job.status] = status_counts.get(job.status, 0) + 1
            
            if job.completed_at and job.started_at:
                duration = (job.completed_at - job.started_at).total_seconds()
                total_duration += duration
                duration_count += 1
            
            total_products += job.products_extracted
        
        completed_jobs = status_counts.get('completed', 0)
        failed_jobs = status_counts.get('failed', 0)
        success_rate = (completed_jobs / (completed_jobs + failed_jobs) * 100) if (completed_jobs + failed_jobs) > 0 else 0
        
        return {
            'total_jobs': total_jobs,
            'pending_jobs': status_counts.get('pending', 0),
            'running_jobs': status_counts.get('running', 0),
            'completed_jobs': completed_jobs,
            'failed_jobs': failed_jobs,
            'success_rate': round(success_rate, 2),
            'average_duration': round(total_duration / duration_count, 2) if duration_count > 0 else 0,
            'total_products_extracted': total_products
        }
    
    async def cancel_job(self, job_id: str) -> bool:
        """Cancel a running job."""
        job = self.jobs.get(job_id)
        if not job:
            return False
        
        if job.status in ['pending', 'running']:
            job.status = 'cancelled'
            job.completed_at = datetime.now()
            await self.update_job(job)
            
            self.logger.info("Job cancelled", job_id=job_id)
            return True
        
        return False
    
    async def retry_job(self, job_id: str) -> bool:
        """Retry a failed job."""
        job = self.jobs.get(job_id)
        if not job:
            return False
        
        if job.status == 'failed':
            job.status = 'pending'
            job.retry_count += 1
            job.error_message = None
            job.started_at = None
            job.completed_at = None
            
            await self.update_job(job)
            
            self.logger.info("Job retry initiated", 
                           job_id=job_id, 
                           retry_count=job.retry_count)
            return True
        
        return False
    
    async def get_active_jobs(self) -> List[ScrapingJob]:
        """Get currently active (pending/running) jobs."""
        return [job for job in self.jobs.values() 
                if job.status in ['pending', 'running']]
    
    async def get_recent_jobs(self, hours: int = 24) -> List[ScrapingJob]:
        """Get jobs from the last N hours."""
        cutoff = datetime.now() - timedelta(hours=hours)
        
        recent_jobs = []
        for job in list(self.jobs.values()) + self.job_history:
            if job.created_at > cutoff:
                recent_jobs.append(job)
        
        return sorted(recent_jobs, key=lambda x: x.created_at, reverse=True)
    
    async def _load_jobs(self):
        """Load jobs from storage."""
        try:
            if self.storage_file.exists():
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Load active jobs
                for job_data in data.get('active_jobs', []):
                    job = ScrapingJob(**job_data)
                    self.jobs[job.job_id] = job
                
                # Load job history
                for job_data in data.get('job_history', []):
                    job = ScrapingJob(**job_data)
                    self.job_history.append(job)
                
                self.logger.info("Jobs loaded from storage", 
                               active_jobs=len(self.jobs),
                               history_jobs=len(self.job_history))
        
        except Exception as e:
            self.logger.error("Failed to load jobs from storage", error=str(e))
    
    async def _save_jobs(self):
        """Save jobs to storage."""
        try:
            # Ensure directory exists
            self.storage_file.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                'active_jobs': [job.dict() for job in self.jobs.values()],
                'job_history': [job.dict() for job in self.job_history[-1000:]]  # Keep last 1000
            }
            
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)
        
        except Exception as e:
            self.logger.error("Failed to save jobs to storage", error=str(e))
    
    async def _archive_old_jobs(self):
        """Archive old completed jobs to history."""
        cutoff = datetime.now() - timedelta(hours=1)  # Archive jobs older than 1 hour
        
        jobs_to_archive = []
        for job_id, job in list(self.jobs.items()):
            if (job.status in ['completed', 'failed'] and 
                job.completed_at and job.completed_at < cutoff):
                jobs_to_archive.append(job_id)
        
        for job_id in jobs_to_archive:
            job = self.jobs.pop(job_id)
            if job not in self.job_history:
                self.job_history.append(job)
        
        if jobs_to_archive:
            self.logger.info("Jobs archived", count=len(jobs_to_archive))
    
    async def _cleanup_task(self):
        """Background task for job cleanup."""
        while True:
            try:
                await asyncio.sleep(3600)  # Run every hour
                
                # Clean up old jobs
                cutoff = datetime.now() - timedelta(days=self.job_retention_days)
                
                # Remove old history
                self.job_history = [
                    job for job in self.job_history 
                    if job.created_at > cutoff
                ]
                
                # Archive old active jobs
                await self._archive_old_jobs()
                
                # Save changes
                await self._save_jobs()
                
                self.logger.info("Job cleanup completed")
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error("Job cleanup error", error=str(e))
