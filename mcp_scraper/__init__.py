"""
MCP E-commerce Scraper

A Model Context Protocol (MCP) server for dynamic e-commerce product data extraction.
"""

__version__ = "1.0.0"
__author__ = "MCP Scraper Team"
__email__ = "team@mcpscraper.com"

from .server import MCPScraperServer
from .services import ScrapingService, URLValidationService
from .ai import AttributeExtractor
from .exporters import CSVExporter, ExcelExporter
from .monitoring import Logger, MetricsCollector

__all__ = [
    "MCPScraperServer",
    "ScrapingService", 
    "URLValidationService",
    "AttributeExtractor",
    "CSVExporter",
    "ExcelExporter", 
    "Logger",
    "MetricsCollector",
]
