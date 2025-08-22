"""MCP Client for interacting with the scraper server."""

import asyncio
import json
import sys
from typing import Dict, Any, List, Optional
from datetime import datetime
from contextlib import asynccontextmanager

from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


class MCPScraperClient:
    """Client for interacting with MCP Scraper Server."""

    def __init__(self, server_command: str = "python", server_args: List[str] = None):
        if server_args is None:
            server_args = ["run_server.py"]

        self.server_params = StdioServerParameters(
            command=server_command,
            args=server_args
        )
        self.session = None
        self.tools = {}
        self.resources = {}
        self._read_stream = None
        self._write_stream = None
        self._client_context = None

    async def connect(self):
        """Connect to the MCP server."""
        try:
            # Create stdio client connection
            self._client_context = stdio_client(self.server_params)
            self._read_stream, self._write_stream = await self._client_context.__aenter__()

            # Create client session
            self.session = ClientSession(
                read_stream=self._read_stream,
                write_stream=self._write_stream
            )

            # Initialize the session
            await self._initialize_session()

            # Load available tools and resources
            await self._load_tools()
            await self._load_resources()

            print(f"✅ Connected to MCP Scraper Server")

        except Exception as e:
            print(f"❌ Failed to connect to server: {e}")
            if self._client_context:
                try:
                    await self._client_context.__aexit__(None, None, None)
                except:
                    pass
            raise

    async def disconnect(self):
        """Disconnect from the MCP server."""
        if self._client_context:
            try:
                await self._client_context.__aexit__(None, None, None)
            except:
                pass
            print("🔌 Disconnected from MCP Scraper Server")

    async def _initialize_session(self):
        """Initialize the MCP session."""
        # Use the built-in initialize method
        await self.session.initialize()
    
    async def _load_tools(self):
        """Load available tools from the server."""
        try:
            tools_response = await self.session.list_tools()
            self.tools = {tool.name: tool for tool in tools_response.tools}
            print(f"📋 Loaded {len(self.tools)} tools: {list(self.tools.keys())}")
        except Exception as e:
            print(f"⚠️ Failed to load tools: {e}")

    async def _load_resources(self):
        """Load available resources from the server."""
        try:
            resources_response = await self.session.list_resources()
            self.resources = {resource.uri: resource for resource in resources_response.resources}
            print(f"📁 Loaded {len(self.resources)} resources: {list(self.resources.keys())}")
        except Exception as e:
            print(f"⚠️ Failed to load resources: {e}")
    
    async def scrape_url(self, url: str, export_format: str = "csv", 
                        max_products: int = 100) -> Dict[str, Any]:
        """Submit a URL for scraping."""
        try:
            result = await self.session.call_tool(
                name="scrape_url",
                arguments={
                    "url": url,
                    "export_format": export_format,
                    "max_products": max_products
                }
            )

            # Extract response data from tool result
            if result.content:
                # Assuming the tool returns JSON content
                import json
                response_data = json.loads(result.content[0].text) if result.content[0].text else {}
                job_id = response_data.get("job_id")

                print(f"🚀 Scraping job submitted: {job_id}")
                return {
                    "job_id": job_id,
                    "status": "submitted",
                    "url": url,
                    "export_format": export_format,
                    "max_products": max_products
                }
            else:
                raise Exception("No content in tool response")
            
        except Exception as e:
            print(f"❌ Failed to submit scraping job: {e}")
            raise
    
    async def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """Get the status of a scraping job."""
        try:
            result = await self.session.call_tool(
                name="get_job_status",
                arguments={"job_id": job_id}
            )

            if result.content:
                import json
                return json.loads(result.content[0].text) if result.content[0].text else {}
            else:
                raise Exception("No content in tool response")

        except Exception as e:
            print(f"❌ Failed to get job status: {e}")
            raise
    
    async def list_jobs(self, status: Optional[str] = None,
                       limit: int = 20) -> Dict[str, Any]:
        """List scraping jobs."""
        try:
            args = {"limit": limit}
            if status:
                args["status"] = status

            result = await self.session.call_tool(
                name="list_jobs",
                arguments=args
            )

            if result.content:
                import json
                return json.loads(result.content[0].text) if result.content[0].text else {}
            else:
                raise Exception("No content in tool response")

        except Exception as e:
            print(f"❌ Failed to list jobs: {e}")
            raise
    
    async def download_export(self, job_id: str, format: str = "csv") -> Dict[str, Any]:
        """Download export file for a job."""
        try:
            result = await self.session.call_tool(
                name="download_export",
                arguments={"job_id": job_id, "format": format}
            )

            if result.content:
                import json
                return json.loads(result.content[0].text) if result.content[0].text else {}
            else:
                raise Exception("No content in tool response")

        except Exception as e:
            print(f"❌ Failed to download export: {e}")
            raise
    
    async def get_metrics(self, metric_type: str = "all") -> Dict[str, Any]:
        """Get server metrics."""
        try:
            result = await self.session.call_tool(
                name="get_metrics",
                arguments={"metric_type": metric_type}
            )

            if result.content:
                import json
                return json.loads(result.content[0].text) if result.content[0].text else {}
            else:
                raise Exception("No content in tool response")

        except Exception as e:
            print(f"❌ Failed to get metrics: {e}")
            raise
    
    async def monitor_job(self, job_id: str, poll_interval: int = 5) -> Dict[str, Any]:
        """Monitor a job until completion."""
        print(f"👀 Monitoring job {job_id}...")
        
        while True:
            try:
                status = await self.get_job_status(job_id)
                job_status = status.get("status", "unknown")
                
                print(f"📊 Job {job_id}: {job_status}")
                
                if job_status in ["completed", "failed"]:
                    return status
                
                await asyncio.sleep(poll_interval)
                
            except Exception as e:
                print(f"⚠️ Error monitoring job: {e}")
                await asyncio.sleep(poll_interval)
    
    def print_job_summary(self, job_data: Dict[str, Any]):
        """Print a formatted job summary."""
        print("\n" + "="*50)
        print(f"📋 Job Summary: {job_data.get('job_id', 'Unknown')}")
        print("="*50)
        print(f"🌐 URL: {job_data.get('url', 'N/A')}")
        print(f"📊 Status: {job_data.get('status', 'N/A')}")
        print(f"📅 Created: {job_data.get('created_at', 'N/A')}")
        
        if job_data.get('started_at'):
            print(f"🚀 Started: {job_data.get('started_at')}")
        
        if job_data.get('completed_at'):
            print(f"✅ Completed: {job_data.get('completed_at')}")
        
        print(f"🛍️ Products Found: {job_data.get('products_found', 0)}")
        print(f"📦 Products Extracted: {job_data.get('products_extracted', 0)}")
        
        if job_data.get('export_files'):
            print(f"📁 Export Files: {len(job_data.get('export_files', []))}")
        
        if job_data.get('error_message'):
            print(f"❌ Error: {job_data.get('error_message')}")
        
        print("="*50 + "\n")
    
    def print_metrics_summary(self, metrics_data: Dict[str, Any]):
        """Print a formatted metrics summary."""
        metrics = metrics_data.get('metrics', {})
        
        print("\n" + "="*50)
        print("📊 Server Metrics")
        print("="*50)
        
        # Job metrics
        if 'jobs' in metrics:
            jobs = metrics['jobs']
            print(f"📋 Total Jobs: {jobs.get('total_jobs', 0)}")
            print(f"✅ Successful: {jobs.get('successful_jobs', 0)}")
            print(f"❌ Failed: {jobs.get('failed_jobs', 0)}")
            print(f"📈 Success Rate: {jobs.get('success_rate_percent', 0)}%")
            print(f"🛍️ Total Products: {jobs.get('total_products_extracted', 0)}")
        
        # Performance metrics
        if 'performance' in metrics:
            perf = metrics['performance']
            print(f"⏱️ Avg Response Time: {perf.get('response_time_p50', 0)}s")
            print(f"🔥 95th Percentile: {perf.get('response_time_p95', 0)}s")
            print(f"💾 Avg Memory: {perf.get('average_memory_mb', 0)} MB")
            print(f"🖥️ Avg CPU: {perf.get('average_cpu_percent', 0)}%")
        
        # System metrics
        if 'system' in metrics:
            system = metrics['system']
            print(f"💻 CPU Usage: {system.get('cpu_percent', 0)}%")
            print(f"🧠 Memory Usage: {system.get('memory_percent', 0)}%")
            print(f"💽 Disk Usage: {system.get('disk_percent', 0)}%")
        
        print("="*50 + "\n")


class InteractiveDashboard:
    """Interactive command-line dashboard for MCP Scraper."""
    
    def __init__(self, client: MCPScraperClient):
        self.client = client
        self.running = True
    
    async def start(self):
        """Start the interactive dashboard."""
        print("\n🎛️ MCP Scraper Interactive Dashboard")
        print("Type 'help' for available commands or 'quit' to exit\n")
        
        while self.running:
            try:
                command = input("mcp-scraper> ").strip().lower()
                
                if not command:
                    continue
                
                await self.handle_command(command)
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    async def handle_command(self, command: str):
        """Handle dashboard commands."""
        parts = command.split()
        cmd = parts[0] if parts else ""
        
        if cmd == "help":
            self.show_help()
        elif cmd == "quit" or cmd == "exit":
            self.running = False
        elif cmd == "scrape":
            await self.handle_scrape(parts[1:])
        elif cmd == "status":
            await self.handle_status(parts[1:])
        elif cmd == "jobs":
            await self.handle_jobs(parts[1:])
        elif cmd == "monitor":
            await self.handle_monitor(parts[1:])
        elif cmd == "download":
            await self.handle_download(parts[1:])
        elif cmd == "metrics":
            await self.handle_metrics()
        else:
            print(f"❓ Unknown command: {cmd}. Type 'help' for available commands.")
    
    def show_help(self):
        """Show available commands."""
        print("\n📚 Available Commands:")
        print("  scrape <url> [format] [max_products] - Submit URL for scraping")
        print("  status <job_id>                      - Get job status")
        print("  jobs [status]                       - List jobs")
        print("  monitor <job_id>                    - Monitor job until completion")
        print("  download <job_id> [format]          - Download export file")
        print("  metrics                             - Show server metrics")
        print("  help                                - Show this help")
        print("  quit/exit                           - Exit dashboard\n")
    
    async def handle_scrape(self, args: List[str]):
        """Handle scrape command."""
        if not args:
            print("❌ URL required. Usage: scrape <url> [format] [max_products]")
            return
        
        url = args[0]
        format = args[1] if len(args) > 1 else "csv"
        max_products = int(args[2]) if len(args) > 2 else 100
        
        result = await self.client.scrape_url(url, format, max_products)
        print(f"✅ Job submitted: {result.get('job_id')}")
    
    async def handle_status(self, args: List[str]):
        """Handle status command."""
        if not args:
            print("❌ Job ID required. Usage: status <job_id>")
            return
        
        job_id = args[0]
        status = await self.client.get_job_status(job_id)
        self.client.print_job_summary(status)
    
    async def handle_jobs(self, args: List[str]):
        """Handle jobs command."""
        status_filter = args[0] if args else None
        jobs = await self.client.list_jobs(status_filter)
        
        print(f"\n📋 Jobs (Total: {jobs.get('total', 0)}):")
        for job in jobs.get('jobs', []):
            print(f"  {job['job_id'][:8]}... | {job['status']} | {job['url'][:50]}...")
        print()
    
    async def handle_monitor(self, args: List[str]):
        """Handle monitor command."""
        if not args:
            print("❌ Job ID required. Usage: monitor <job_id>")
            return
        
        job_id = args[0]
        final_status = await self.client.monitor_job(job_id)
        self.client.print_job_summary(final_status)
    
    async def handle_download(self, args: List[str]):
        """Handle download command."""
        if not args:
            print("❌ Job ID required. Usage: download <job_id> [format]")
            return
        
        job_id = args[0]
        format = args[1] if len(args) > 1 else "csv"
        
        result = await self.client.download_export(job_id, format)
        print(f"📁 Export file: {result.get('export_file')}")
        print(f"📍 Path: {result.get('export_path')}")
        print(f"📏 Size: {result.get('file_size', 0)} bytes")
    
    async def handle_metrics(self):
        """Handle metrics command."""
        metrics = await self.client.get_metrics()
        self.client.print_metrics_summary(metrics)


async def main():
    """Main entry point for the client."""
    client = MCPScraperClient()
    
    try:
        await client.connect()
        
        dashboard = InteractiveDashboard(client)
        await dashboard.start()
        
    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
