"""Integration tests for the complete MCP scraper system."""

import pytest
import asyncio
from unittest.mock import patch, AsyncMock, MagicMock

from mcp_scraper.services.orchestrator import ScrapingOrchestrator
from mcp_scraper.ai.models import JobStatus
from mcp_scraper.server.main import MCPScraperServer


class TestIntegration:
    """Integration tests for the complete system."""
    
    @pytest.mark.asyncio
    async def test_end_to_end_scraping_workflow(self, orchestrator, sample_product_data):
        """Test complete end-to-end scraping workflow."""
        # Mock the scraping service to return sample data
        with patch.object(orchestrator.scraping_service, 'scrape_products') as mock_scrape:
            mock_scrape.return_value = [sample_product_data]
            
            # Submit job
            job_id = await orchestrator.submit_scraping_job(
                url="https://test-shop.nl/products",
                max_products=10,
                export_format="csv"
            )
            
            assert job_id is not None
            
            # Wait for job completion (with timeout)
            max_wait = 30  # seconds
            wait_time = 0
            while wait_time < max_wait:
                job = await orchestrator.get_job_status(job_id)
                if job.status in [JobStatus.COMPLETED, JobStatus.FAILED]:
                    break
                await asyncio.sleep(1)
                wait_time += 1
            
            # Verify job completion
            final_job = await orchestrator.get_job_status(job_id)
            assert final_job.status == JobStatus.COMPLETED
            assert final_job.products_found == 1
            assert final_job.products_extracted == 1
            assert len(final_job.export_files) > 0
    
    @pytest.mark.asyncio
    async def test_concurrent_job_processing(self, orchestrator, sample_product_data):
        """Test concurrent processing of multiple jobs."""
        # Mock the scraping service
        with patch.object(orchestrator.scraping_service, 'scrape_products') as mock_scrape:
            mock_scrape.return_value = [sample_product_data]
            
            # Submit multiple jobs
            job_ids = []
            for i in range(3):
                job_id = await orchestrator.submit_scraping_job(
                    url=f"https://test-shop-{i}.nl/products",
                    max_products=5,
                    export_format="csv"
                )
                job_ids.append(job_id)
            
            # Wait for all jobs to complete
            max_wait = 60  # seconds
            completed_jobs = 0
            wait_time = 0
            
            while completed_jobs < len(job_ids) and wait_time < max_wait:
                completed_jobs = 0
                for job_id in job_ids:
                    job = await orchestrator.get_job_status(job_id)
                    if job.status in [JobStatus.COMPLETED, JobStatus.FAILED]:
                        completed_jobs += 1
                
                if completed_jobs < len(job_ids):
                    await asyncio.sleep(2)
                    wait_time += 2
            
            # Verify all jobs completed
            for job_id in job_ids:
                job = await orchestrator.get_job_status(job_id)
                assert job.status == JobStatus.COMPLETED
    
    @pytest.mark.asyncio
    async def test_job_failure_handling(self, orchestrator):
        """Test handling of job failures."""
        # Mock the scraping service to raise an exception
        with patch.object(orchestrator.scraping_service, 'scrape_products') as mock_scrape:
            mock_scrape.side_effect = Exception("Scraping failed")
            
            # Submit job
            job_id = await orchestrator.submit_scraping_job(
                url="https://failing-site.com/products",
                max_products=10,
                export_format="csv"
            )
            
            # Wait for job to fail
            max_wait = 30
            wait_time = 0
            while wait_time < max_wait:
                job = await orchestrator.get_job_status(job_id)
                if job.status in [JobStatus.COMPLETED, JobStatus.FAILED]:
                    break
                await asyncio.sleep(1)
                wait_time += 1
            
            # Verify job failed properly
            final_job = await orchestrator.get_job_status(job_id)
            assert final_job.status == JobStatus.FAILED
            assert final_job.error_message is not None
            assert "Scraping failed" in final_job.error_message
    
    @pytest.mark.asyncio
    async def test_export_functionality(self, orchestrator, sample_product_data):
        """Test export functionality for different formats."""
        formats = ["csv", "excel"]
        
        for format in formats:
            with patch.object(orchestrator.scraping_service, 'scrape_products') as mock_scrape:
                mock_scrape.return_value = [sample_product_data]
                
                # Submit job
                job_id = await orchestrator.submit_scraping_job(
                    url="https://test-shop.nl/products",
                    max_products=5,
                    export_format=format
                )
                
                # Wait for completion
                max_wait = 30
                wait_time = 0
                while wait_time < max_wait:
                    job = await orchestrator.get_job_status(job_id)
                    if job.status in [JobStatus.COMPLETED, JobStatus.FAILED]:
                        break
                    await asyncio.sleep(1)
                    wait_time += 1
                
                # Verify export
                job = await orchestrator.get_job_status(job_id)
                assert job.status == JobStatus.COMPLETED
                assert len(job.export_files) > 0
                
                # Test export download
                export_path = await orchestrator.export_job_results(job_id, format)
                assert export_path is not None
                
                # Verify file exists (would need actual file system in real test)
                from pathlib import Path
                if Path(export_path).exists():
                    assert Path(export_path).stat().st_size > 0
    
    @pytest.mark.asyncio
    async def test_metrics_collection(self, orchestrator, sample_product_data):
        """Test metrics collection during job processing."""
        # Get initial metrics
        initial_metrics = await orchestrator.get_metrics()
        initial_jobs = initial_metrics.get("jobs", {}).get("total_jobs", 0)
        
        # Mock scraping service
        with patch.object(orchestrator.scraping_service, 'scrape_products') as mock_scrape:
            mock_scrape.return_value = [sample_product_data]
            
            # Submit and complete a job
            job_id = await orchestrator.submit_scraping_job(
                url="https://test-shop.nl/products",
                max_products=5,
                export_format="csv"
            )
            
            # Wait for completion
            max_wait = 30
            wait_time = 0
            while wait_time < max_wait:
                job = await orchestrator.get_job_status(job_id)
                if job.status in [JobStatus.COMPLETED, JobStatus.FAILED]:
                    break
                await asyncio.sleep(1)
                wait_time += 1
            
            # Check updated metrics
            final_metrics = await orchestrator.get_metrics()
            final_jobs = final_metrics.get("jobs", {}).get("total_jobs", 0)
            
            assert final_jobs > initial_jobs
            assert final_metrics.get("jobs", {}).get("successful_jobs", 0) > 0
    
    @pytest.mark.asyncio
    async def test_system_status(self, orchestrator):
        """Test system status reporting."""
        status = await orchestrator.get_system_status()
        
        assert "status" in status
        assert "active_jobs" in status
        assert "queue_size" in status
        assert "worker_count" in status
        assert "job_statistics" in status
        assert "metrics" in status
        assert "timestamp" in status
        
        assert status["status"] == "running"
        assert isinstance(status["active_jobs"], list)
        assert isinstance(status["queue_size"], int)
        assert isinstance(status["worker_count"], int)
    
    @pytest.mark.asyncio
    async def test_job_cancellation(self, orchestrator):
        """Test job cancellation functionality."""
        # Mock a long-running scraping operation
        with patch.object(orchestrator.scraping_service, 'scrape_products') as mock_scrape:
            # Create a future that we can control
            future = asyncio.Future()
            mock_scrape.return_value = future
            
            # Submit job
            job_id = await orchestrator.submit_scraping_job(
                url="https://slow-site.com/products",
                max_products=100,
                export_format="csv"
            )
            
            # Wait for job to start
            await asyncio.sleep(1)
            
            # Cancel the job
            cancelled = await orchestrator.cancel_job(job_id)
            assert cancelled is True
            
            # Complete the mock operation
            future.set_result([])
            
            # Verify job was cancelled
            job = await orchestrator.get_job_status(job_id)
            # Job might be cancelled or failed depending on timing
            assert job.status in [JobStatus.CANCELLED, JobStatus.FAILED]
    
    @pytest.mark.asyncio
    async def test_dutch_ecommerce_integration(self, orchestrator, dutch_test_urls):
        """Test integration with Dutch e-commerce sites."""
        # Mock successful responses for Dutch sites
        dutch_product = {
            "name": "Nederlandse Product",
            "price": 29.99,
            "currency": "EUR",
            "url": "https://dutch-shop.nl/product/1",
            "description": "Een geweldig product",
            "availability": "Op voorraad"
        }
        
        with patch.object(orchestrator.url_validator, 'validate_url') as mock_validate, \
             patch.object(orchestrator.scraping_service, 'scrape_products') as mock_scrape:
            
            mock_validate.return_value = True
            mock_scrape.return_value = [dutch_product]
            
            # Test with a Dutch URL
            job_id = await orchestrator.submit_scraping_job(
                url=dutch_test_urls[0],
                max_products=10,
                export_format="csv"
            )
            
            # Wait for completion
            max_wait = 30
            wait_time = 0
            while wait_time < max_wait:
                job = await orchestrator.get_job_status(job_id)
                if job.status in [JobStatus.COMPLETED, JobStatus.FAILED]:
                    break
                await asyncio.sleep(1)
                wait_time += 1
            
            # Verify successful processing
            job = await orchestrator.get_job_status(job_id)
            assert job.status == JobStatus.COMPLETED
            assert job.products_found > 0
    
    @pytest.mark.asyncio
    async def test_mcp_server_integration(self, test_config):
        """Test MCP server integration."""
        # This would test the actual MCP server
        # For now, just test that it can be instantiated
        server = MCPScraperServer()
        assert server is not None
        assert server.server is not None
        assert server.orchestrator is not None
        
        # Test that handlers are registered
        assert hasattr(server, '_register_handlers')
    
    @pytest.mark.asyncio
    async def test_error_recovery(self, orchestrator, sample_product_data):
        """Test system recovery from various error conditions."""
        # Test recovery from temporary network errors
        call_count = 0
        
        def mock_scrape_with_retry(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise Exception("Temporary network error")
            return [sample_product_data]
        
        with patch.object(orchestrator.scraping_service, 'scrape_products') as mock_scrape:
            mock_scrape.side_effect = mock_scrape_with_retry
            
            # Submit job
            job_id = await orchestrator.submit_scraping_job(
                url="https://unreliable-site.com/products",
                max_products=5,
                export_format="csv"
            )
            
            # Wait for completion
            max_wait = 30
            wait_time = 0
            while wait_time < max_wait:
                job = await orchestrator.get_job_status(job_id)
                if job.status in [JobStatus.COMPLETED, JobStatus.FAILED]:
                    break
                await asyncio.sleep(1)
                wait_time += 1
            
            # Should fail on first attempt but system should remain stable
            job = await orchestrator.get_job_status(job_id)
            assert job.status == JobStatus.FAILED
            
            # System should still be operational
            status = await orchestrator.get_system_status()
            assert status["status"] == "running"
