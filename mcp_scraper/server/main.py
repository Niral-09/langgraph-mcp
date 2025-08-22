"""Main MCP Server implementation."""

import asyncio
import logging
from typing import Any, Dict, List, Optional
from contextlib import asynccontextmanager

from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.types import (
    Resource,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
)

from ..utils.config import config
from ..monitoring.logger import Logger
from ..services.orchestrator import ScrapingOrchestrator
from .handlers import RequestHandler
from .resources import ResourceManager


class MCPScraperServer:
    """Main MCP server for e-commerce scraping."""
    
    def __init__(self):
        self.server = Server("mcp-scraper")
        self.logger = Logger()
        self.orchestrator = ScrapingOrchestrator()
        self.request_handler = RequestHandler(
            orchestrator=self.orchestrator
        )
        self.resource_manager = ResourceManager()

        # Register MCP handlers
        self._register_handlers()
    
    def _register_handlers(self):
        """Register MCP server handlers."""
        
        # Tools
        @self.server.list_tools()
        async def handle_list_tools() -> List[Tool]:
            """List available tools."""
            return [
                Tool(
                    name="scrape_url",
                    description="Scrape product data from an e-commerce URL",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "format": "uri",
                                "description": "E-commerce website URL to scrape"
                            },
                            "export_format": {
                                "type": "string",
                                "enum": ["csv", "excel"],
                                "default": "csv",
                                "description": "Export format for results"
                            },
                            "max_products": {
                                "type": "integer",
                                "minimum": 1,
                                "maximum": 1000,
                                "default": 100,
                                "description": "Maximum number of products to extract"
                            }
                        },
                        "required": ["url"]
                    }
                ),
                Tool(
                    name="get_job_status",
                    description="Get the status of a scraping job",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "job_id": {
                                "type": "string",
                                "description": "Job ID to check status for"
                            }
                        },
                        "required": ["job_id"]
                    }
                ),
                Tool(
                    name="list_jobs",
                    description="List all scraping jobs",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "status": {
                                "type": "string",
                                "enum": ["pending", "running", "completed", "failed"],
                                "description": "Filter jobs by status"
                            },
                            "limit": {
                                "type": "integer",
                                "minimum": 1,
                                "maximum": 100,
                                "default": 20,
                                "description": "Maximum number of jobs to return"
                            }
                        }
                    }
                ),
                Tool(
                    name="download_export",
                    description="Download export file for a completed job",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "job_id": {
                                "type": "string",
                                "description": "Job ID to download export for"
                            }
                        },
                        "required": ["job_id"]
                    }
                ),
                Tool(
                    name="get_metrics",
                    description="Get server performance metrics",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "metric_type": {
                                "type": "string",
                                "enum": ["performance", "jobs", "errors", "all"],
                                "default": "all",
                                "description": "Type of metrics to retrieve"
                            }
                        }
                    }
                )
            ]
        
        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls."""
            try:
                if name == "scrape_url":
                    result = await self.request_handler.handle_scrape_url(arguments)
                elif name == "get_job_status":
                    result = await self.request_handler.handle_get_job_status(arguments)
                elif name == "list_jobs":
                    result = await self.request_handler.handle_list_jobs(arguments)
                elif name == "download_export":
                    result = await self.request_handler.handle_download_export(arguments)
                elif name == "get_metrics":
                    result = await self.request_handler.handle_get_metrics(arguments)
                else:
                    raise ValueError(f"Unknown tool: {name}")
                
                return [TextContent(type="text", text=str(result))]
            
            except Exception as e:
                self.logger.error(f"Tool call failed: {name}", error=str(e))
                return [TextContent(type="text", text=f"Error: {str(e)}")]
        
        # Resources
        @self.server.list_resources()
        async def handle_list_resources() -> List[Resource]:
            """List available resources."""
            return await self.resource_manager.list_resources()
        
        @self.server.read_resource()
        async def handle_read_resource(uri: str) -> str:
            """Read a resource."""
            return await self.resource_manager.read_resource(uri)
    
    async def start(self):
        """Start the MCP server."""
        self.logger.info("Starting MCP Scraper Server",
                        host=config.mcp_server_host,
                        port=config.mcp_server_port)

        # Initialize orchestrator
        await self.orchestrator.initialize()

        # MCP server is ready to handle requests
        # The actual server communication happens via stdio
        self.logger.info("MCP server is ready to handle requests")
    
    async def stop(self):
        """Stop the MCP server."""
        self.logger.info("Stopping MCP Scraper Server")

        # Cleanup orchestrator
        await self.orchestrator.cleanup()
    
    @asynccontextmanager
    async def lifespan(self):
        """Server lifespan context manager."""
        try:
            await self.start()
            yield
        finally:
            await self.stop()


async def main():
    """Main entry point."""
    server = MCPScraperServer()
    async with server.lifespan():
        # Keep the server running
        await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
