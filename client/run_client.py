#!/usr/bin/env python3
"""CLI script to run MCP Scraper clients."""

import argparse
import asyncio
import sys
from pathlib import Path

# Add the parent directory to the path so we can import from mcp_scraper
sys.path.insert(0, str(Path(__file__).parent.parent))

from client.mcp_client import MCPScraperClient, InteractiveDashboard
from client.web_dashboard import WebDashboard


async def run_cli_client(server_command: str = "python", server_args: list = None):
    """Run the command-line client."""
    if server_args is None:
        server_args = ["run_server.py"]

    client = MCPScraperClient(server_command, server_args)

    try:
        await client.connect()
        dashboard = InteractiveDashboard(client)
        await dashboard.start()
    finally:
        await client.disconnect()


def run_web_dashboard(server_url: str, host: str, port: int):
    """Run the web dashboard."""
    dashboard = WebDashboard(server_url)
    print(f"🌐 Starting web dashboard at http://{host}:{port}")
    print(f"📡 Connecting to MCP server at {server_url}")
    dashboard.run(host, port)


async def test_connection(server_command: str = "python", server_args: list = None):
    """Test connection to MCP server."""
    if server_args is None:
        server_args = ["run_server.py"]

    client = MCPScraperClient(server_command, server_args)
    
    try:
        print(f"🔍 Testing connection to MCP server...")
        await client.connect()
        
        # Test basic functionality
        print("✅ Connection successful!")
        
        # Get metrics
        metrics = await client.get_metrics()
        print(f"📊 Server metrics retrieved: {len(metrics.get('metrics', {}))} metric categories")
        
        # List jobs
        jobs = await client.list_jobs(limit=5)
        print(f"📋 Found {jobs.get('total', 0)} jobs")
        
        print("🎉 All tests passed!")
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        sys.exit(1)
    finally:
        await client.disconnect()


async def submit_job(url: str, format: str, max_products: int, monitor: bool, server_command: str = "python", server_args: list = None):
    """Submit a scraping job."""
    if server_args is None:
        server_args = ["run_server.py"]

    client = MCPScraperClient(server_command, server_args)
    
    try:
        await client.connect()
        
        print(f"🚀 Submitting scraping job for: {url}")
        result = await client.scrape_url(url, format, max_products)
        job_id = result.get('job_id')
        
        print(f"✅ Job submitted: {job_id}")
        
        if monitor:
            print("👀 Monitoring job progress...")
            final_status = await client.monitor_job(job_id)
            client.print_job_summary(final_status)
            
            if final_status.get('status') == 'completed':
                print("🎉 Job completed successfully!")
                
                # Offer to download
                download = input("📥 Download export file? (y/n): ").lower().strip()
                if download == 'y':
                    download_result = await client.download_export(job_id, format)
                    print(f"📁 Export file: {download_result.get('export_path')}")
        else:
            print(f"💡 Use 'python run_client.py status {job_id}' to check job status")
            
    except Exception as e:
        print(f"❌ Failed to submit job: {e}")
        sys.exit(1)
    finally:
        await client.disconnect()


async def get_job_status(job_id: str, server_command: str = "python", server_args: list = None):
    """Get status of a specific job."""
    if server_args is None:
        server_args = ["run_server.py"]

    client = MCPScraperClient(server_command, server_args)
    
    try:
        await client.connect()
        status = await client.get_job_status(job_id)
        client.print_job_summary(status)
    except Exception as e:
        print(f"❌ Failed to get job status: {e}")
        sys.exit(1)
    finally:
        await client.disconnect()


async def list_jobs(status_filter: str, limit: int, server_command: str = "python", server_args: list = None):
    """List jobs."""
    if server_args is None:
        server_args = ["run_server.py"]

    client = MCPScraperClient(server_command, server_args)
    
    try:
        await client.connect()
        jobs = await client.list_jobs(status_filter, limit)
        
        print(f"\n📋 Jobs (Total: {jobs.get('total', 0)}):")
        print("-" * 80)
        
        for job in jobs.get('jobs', []):
            status_emoji = {
                'completed': '✅',
                'failed': '❌',
                'running': '🔄',
                'pending': '⏳'
            }.get(job['status'], '❓')
            
            print(f"{status_emoji} {job['job_id'][:8]}... | {job['status'].upper()} | {job['url'][:50]}...")
            print(f"   📅 {job['created_at']} | 🛍️ {job.get('products_found', 0)} products")
            print()
            
    except Exception as e:
        print(f"❌ Failed to list jobs: {e}")
        sys.exit(1)
    finally:
        await client.disconnect()


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="MCP Scraper Client")
    parser.add_argument("--server-command", default="python",
                       help="Server command (default: python)")
    parser.add_argument("--server-script", default="run_server.py",
                       help="Server script path (default: run_server.py)")
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Interactive CLI
    cli_parser = subparsers.add_parser("cli", help="Run interactive CLI dashboard")
    
    # Web dashboard
    web_parser = subparsers.add_parser("web", help="Run web dashboard")
    web_parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    web_parser.add_argument("--port", type=int, default=8080, help="Port to bind to")
    
    # Test connection
    test_parser = subparsers.add_parser("test", help="Test connection to MCP server")
    
    # Submit job
    submit_parser = subparsers.add_parser("submit", help="Submit a scraping job")
    submit_parser.add_argument("url", help="URL to scrape")
    submit_parser.add_argument("--format", choices=["csv", "excel"], default="csv", 
                              help="Export format")
    submit_parser.add_argument("--max-products", type=int, default=100, 
                              help="Maximum products to extract")
    submit_parser.add_argument("--monitor", action="store_true", 
                              help="Monitor job until completion")
    
    # Job status
    status_parser = subparsers.add_parser("status", help="Get job status")
    status_parser.add_argument("job_id", help="Job ID to check")
    
    # List jobs
    list_parser = subparsers.add_parser("jobs", help="List jobs")
    list_parser.add_argument("--status", choices=["pending", "running", "completed", "failed"],
                            help="Filter by status")
    list_parser.add_argument("--limit", type=int, default=20, help="Maximum jobs to show")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        server_args = [args.server_script]

        if args.command == "cli":
            asyncio.run(run_cli_client(args.server_command, server_args))
        elif args.command == "web":
            # Web dashboard still uses HTTP, so we'll need to handle this differently
            run_web_dashboard("http://localhost:8080", args.host, args.port)
        elif args.command == "test":
            asyncio.run(test_connection(args.server_command, server_args))
        elif args.command == "submit":
            asyncio.run(submit_job(args.url, args.format,
                                 args.max_products, args.monitor,
                                 args.server_command, server_args))
        elif args.command == "status":
            asyncio.run(get_job_status(args.job_id, args.server_command, server_args))
        elif args.command == "jobs":
            asyncio.run(list_jobs(args.status, args.limit, args.server_command, server_args))
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
