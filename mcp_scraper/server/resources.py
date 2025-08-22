"""Resource management for MCP server."""

import os
import json
from typing import List, Dict, Any
from mcp.types import Resource

from ..utils.config import config
from ..monitoring.logger import Logger


class ResourceManager:
    """Manages MCP server resources."""
    
    def __init__(self):
        self.logger = Logger()
    
    async def list_resources(self) -> List[Resource]:
        """List all available resources."""
        resources = []
        
        # Export files
        export_resources = await self._get_export_resources()
        resources.extend(export_resources)
        
        # Log files
        log_resources = await self._get_log_resources()
        resources.extend(log_resources)
        
        # Configuration
        config_resources = await self._get_config_resources()
        resources.extend(config_resources)
        
        # Metrics
        metrics_resources = await self._get_metrics_resources()
        resources.extend(metrics_resources)
        
        return resources
    
    async def read_resource(self, uri: str) -> str:
        """Read a specific resource."""
        try:
            if uri.startswith("export://"):
                return await self._read_export_file(uri)
            elif uri.startswith("log://"):
                return await self._read_log_file(uri)
            elif uri.startswith("config://"):
                return await self._read_config(uri)
            elif uri.startswith("metrics://"):
                return await self._read_metrics(uri)
            else:
                raise ValueError(f"Unknown resource URI: {uri}")
        
        except Exception as e:
            self.logger.error("Failed to read resource", uri=uri, error=str(e))
            raise
    
    async def _get_export_resources(self) -> List[Resource]:
        """Get export file resources."""
        resources = []
        
        try:
            export_dir = config.export_dir
            if os.path.exists(export_dir):
                for filename in os.listdir(export_dir):
                    if filename.endswith(('.csv', '.xlsx')):
                        file_path = os.path.join(export_dir, filename)
                        file_size = os.path.getsize(file_path)
                        
                        resources.append(Resource(
                            uri=f"export://{filename}",
                            name=f"Export: {filename}",
                            description=f"Export file ({file_size} bytes)",
                            mimeType="text/csv" if filename.endswith('.csv') else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        ))
        
        except Exception as e:
            self.logger.error("Failed to list export resources", error=str(e))
        
        return resources
    
    async def _get_log_resources(self) -> List[Resource]:
        """Get log file resources."""
        resources = []
        
        # Add current log
        resources.append(Resource(
            uri="log://current",
            name="Current Log",
            description="Current application log",
            mimeType="text/plain"
        ))
        
        # Add error log
        resources.append(Resource(
            uri="log://errors",
            name="Error Log",
            description="Error log entries",
            mimeType="text/plain"
        ))
        
        return resources
    
    async def _get_config_resources(self) -> List[Resource]:
        """Get configuration resources."""
        return [
            Resource(
                uri="config://current",
                name="Current Configuration",
                description="Current server configuration",
                mimeType="application/json"
            ),
            Resource(
                uri="config://schema",
                name="Configuration Schema",
                description="Configuration schema and documentation",
                mimeType="application/json"
            )
        ]
    
    async def _get_metrics_resources(self) -> List[Resource]:
        """Get metrics resources."""
        return [
            Resource(
                uri="metrics://performance",
                name="Performance Metrics",
                description="Server performance metrics",
                mimeType="application/json"
            ),
            Resource(
                uri="metrics://jobs",
                name="Job Metrics",
                description="Scraping job statistics",
                mimeType="application/json"
            ),
            Resource(
                uri="metrics://errors",
                name="Error Metrics",
                description="Error statistics and rates",
                mimeType="application/json"
            )
        ]
    
    async def _read_export_file(self, uri: str) -> str:
        """Read export file content."""
        filename = uri.replace("export://", "")
        file_path = os.path.join(config.export_dir, filename)
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Export file not found: {filename}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    async def _read_log_file(self, uri: str) -> str:
        """Read log content."""
        log_type = uri.replace("log://", "")
        
        if log_type == "current":
            # Return recent log entries
            return await self._get_recent_logs()
        elif log_type == "errors":
            # Return error log entries
            return await self._get_error_logs()
        else:
            raise ValueError(f"Unknown log type: {log_type}")
    
    async def _read_config(self, uri: str) -> str:
        """Read configuration."""
        config_type = uri.replace("config://", "")
        
        if config_type == "current":
            # Return current configuration (sanitized)
            config_dict = {
                "mcp_server_host": config.mcp_server_host,
                "mcp_server_port": config.mcp_server_port,
                "scraping_timeout": config.scraping_timeout,
                "export_dir": config.export_dir,
                "log_level": config.log_level,
                "debug": config.debug
            }
            return json.dumps(config_dict, indent=2)
        
        elif config_type == "schema":
            # Return configuration schema
            schema = {
                "type": "object",
                "properties": {
                    "mcp_server_host": {"type": "string", "description": "MCP server host"},
                    "mcp_server_port": {"type": "integer", "description": "MCP server port"},
                    "scraping_timeout": {"type": "integer", "description": "Scraping timeout in seconds"},
                    "export_dir": {"type": "string", "description": "Export directory path"},
                    "log_level": {"type": "string", "enum": ["DEBUG", "INFO", "WARNING", "ERROR"]},
                    "debug": {"type": "boolean", "description": "Debug mode enabled"}
                }
            }
            return json.dumps(schema, indent=2)
        
        else:
            raise ValueError(f"Unknown config type: {config_type}")
    
    async def _read_metrics(self, uri: str) -> str:
        """Read metrics data."""
        from ..monitoring.metrics import MetricsCollector
        
        metrics_collector = MetricsCollector()
        metrics_type = uri.replace("metrics://", "")
        
        metrics_data = await metrics_collector.get_metrics(metrics_type)
        return json.dumps(metrics_data, indent=2)
    
    async def _get_recent_logs(self) -> str:
        """Get recent log entries."""
        # This would integrate with the actual logging system
        return "Recent log entries would be displayed here"
    
    async def _get_error_logs(self) -> str:
        """Get error log entries."""
        # This would integrate with the actual logging system
        return "Error log entries would be displayed here"
