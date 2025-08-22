"""Request handlers for MCP server."""

import json
from typing import Any, Dict, List, Optional
from datetime import datetime

from ..monitoring.logger import Logger


class RequestHandler:
    """Handles MCP requests and coordinates services."""

    def __init__(self, orchestrator):
        self.orchestrator = orchestrator
        self.logger = Logger()
    
    async def handle_scrape_url(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Handle URL scraping request."""
        url = arguments.get("url")
        export_format = arguments.get("export_format", "csv")
        max_products = arguments.get("max_products", 100)

        if not url:
            raise ValueError("URL is required")

        # Submit job to orchestrator
        job_id = await self.orchestrator.submit_scraping_job(
            url=url,
            max_products=max_products,
            export_format=export_format
        )

        self.logger.info("Scraping job submitted", job_id=job_id, url=url)

        return {
            "job_id": job_id,
            "status": "pending",
            "message": f"Scraping job started for {url}",
            "estimated_time": "30-60 seconds"
        }
    
    async def handle_get_job_status(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Handle job status request."""
        job_id = arguments.get("job_id")

        if not job_id:
            raise ValueError("Job ID is required")

        job = await self.orchestrator.get_job_status(job_id)
        if not job:
            raise ValueError(f"Job not found: {job_id}")

        return {
            "job_id": job_id,
            "status": job.status.value,
            "url": str(job.url),
            "created_at": job.created_at.isoformat() if job.created_at else None,
            "started_at": job.started_at.isoformat() if job.started_at else None,
            "completed_at": job.completed_at.isoformat() if job.completed_at else None,
            "products_found": job.products_found,
            "products_extracted": job.products_extracted,
            "export_files": job.export_files,
            "error_message": job.error_message
        }
    
    async def handle_list_jobs(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Handle list jobs request."""
        status_filter = arguments.get("status")
        limit = arguments.get("limit", 20)

        jobs = await self.orchestrator.list_jobs(status_filter, limit)

        return {
            "jobs": [
                {
                    "job_id": job.job_id,
                    "url": str(job.url),
                    "status": job.status.value,
                    "created_at": job.created_at.isoformat() if job.created_at else None,
                    "products_found": job.products_found,
                    "products_extracted": job.products_extracted,
                    "export_files": len(job.export_files)
                }
                for job in jobs
            ],
            "total": len(jobs)
        }
    
    async def handle_download_export(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Handle export download request."""
        job_id = arguments.get("job_id")
        format = arguments.get("format", "csv")

        if not job_id:
            raise ValueError("Job ID is required")

        # Export job results
        export_path = await self.orchestrator.export_job_results(job_id, format)

        # Get file info
        from pathlib import Path
        file_path = Path(export_path)

        return {
            "job_id": job_id,
            "export_file": file_path.name,
            "export_path": export_path,
            "file_size": file_path.stat().st_size if file_path.exists() else 0,
            "format": format
        }
    
    async def handle_get_metrics(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Handle metrics request."""
        metric_type = arguments.get("metric_type", "all")

        metrics = await self.orchestrator.get_metrics(metric_type)

        return {
            "timestamp": datetime.now().isoformat(),
            "metrics": metrics
        }
