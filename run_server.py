#!/usr/bin/env python3
"""Server runner script for MCP E-commerce Scraper."""

import sys
import asyncio
import argparse
import signal
from pathlib import Path

# Add the current directory to the path
sys.path.insert(0, str(Path(__file__).parent))

from mcp_scraper.server.main import MCPScraperServer
from mcp_scraper.utils.config import config
from mcp_scraper.monitoring.logger import Logger


class ServerRunner:
    """Server runner with graceful shutdown handling."""
    
    def __init__(self):
        self.server = None
        self.logger = Logger()
        self.shutdown_event = asyncio.Event()
    
    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown."""
        def signal_handler(signum, frame):
            print(f"\n🛑 Received signal {signum}, initiating graceful shutdown...")
            self.shutdown_event.set()
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    async def start_server(self):
        """Start the MCP server."""
        try:
            print("🚀 Starting MCP E-commerce Scraper Server...")
            print(f"📡 Server will listen on {config.mcp_server_host}:{config.mcp_server_port}")
            print(f"📊 Web dashboard available at http://{config.web_dashboard_host}:{config.web_dashboard_port}")
            print(f"📁 Data directory: {config.data_dir}")
            print(f"📤 Export directory: {config.export_dir}")
            print(f"📝 Log directory: {config.log_dir}")
            print()
            
            # Initialize server
            self.server = MCPScraperServer()

            print("✅ MCP Server initialized successfully")
            print("🎯 Server is ready to accept connections")
            print("💡 Use Ctrl+C to stop the server")
            print()
            
            # Start server
            await self.server.start()
            
            # Wait for shutdown signal
            await self.shutdown_event.wait()
            
        except Exception as e:
            print(f"❌ Failed to start server: {e}")
            self.logger.error(f"Server startup failed: {e}")
            raise
    
    async def stop_server(self):
        """Stop the MCP server gracefully."""
        if self.server:
            print("🛑 Stopping MCP server...")
            try:
                await self.server.stop()
                print("✅ MCP server stopped successfully")
            except Exception as e:
                print(f"⚠️ Error during server shutdown: {e}")
                self.logger.error(f"Server shutdown error: {e}")
    
    async def run(self):
        """Run the server with graceful shutdown."""
        self.setup_signal_handlers()
        
        try:
            await self.start_server()
        except KeyboardInterrupt:
            print("\n🛑 Keyboard interrupt received")
        except Exception as e:
            print(f"❌ Server error: {e}")
            return 1
        finally:
            await self.stop_server()
        
        return 0


def check_environment():
    """Check if the environment is properly configured."""
    print("🔍 Checking environment...")
    
    issues = []
    
    # Check Python version
    if sys.version_info < (3, 11):
        issues.append(f"Python 3.11+ required, found {sys.version}")
    
    # Check required directories
    required_dirs = [config.export_dir]
    for dir_path in required_dirs:
        path = Path(dir_path)
        if not path.exists():
            try:
                path.mkdir(parents=True, exist_ok=True)
                print(f"📁 Created directory: {dir_path}")
            except Exception as e:
                issues.append(f"Cannot create directory {dir_path}: {e}")
    
    # Check required packages
    try:
        import mcp
        import playwright
        import langchain
        import fastapi
        print("✅ Required packages are installed")
    except ImportError as e:
        issues.append(f"Missing required package: {e}")
    
    # Check configuration
    try:
        from mcp_scraper.utils.config import Config
        Config()
        print("✅ Configuration is valid")
    except Exception as e:
        issues.append(f"Configuration error: {e}")
    
    if issues:
        print("\n❌ Environment issues found:")
        for issue in issues:
            print(f"   • {issue}")
        print("\n💡 Please fix these issues before starting the server")
        return False
    
    print("✅ Environment check passed")
    return True


def print_system_info():
    """Print system information."""
    import platform
    import psutil
    
    print("📊 System Information:")
    print(f"   🖥️  Platform: {platform.system()} {platform.release()}")
    print(f"   🐍 Python: {sys.version.split()[0]}")
    print(f"   💾 Memory: {psutil.virtual_memory().total // (1024**3)} GB")
    print(f"   🔧 CPU Cores: {psutil.cpu_count()}")
    print()


def print_configuration():
    """Print current configuration."""
    print("⚙️ Configuration:")
    print(f"   📡 MCP Server: {config.mcp_server_host}:{config.mcp_server_port}")
    print(f"   🌐 Web Dashboard: {config.web_dashboard_host}:{config.web_dashboard_port}")
    print(f"   🔄 Max Concurrent Jobs: {config.max_concurrent_jobs}")
    print(f"   🤖 AI Extraction: {'Enabled' if config.enable_ai_extraction else 'Disabled'}")
    print(f"   📝 Log Level: {config.log_level}")
    print()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="MCP E-commerce Scraper Server")
    parser.add_argument("--check", action="store_true", help="Check environment and exit")
    parser.add_argument("--info", action="store_true", help="Show system information and exit")
    parser.add_argument("--config", action="store_true", help="Show configuration and exit")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Print banner
    print("=" * 60)
    print("🛍️  MCP E-commerce Scraper Server")
    print("   Intelligent product data extraction for any e-commerce site")
    print("=" * 60)
    print()
    
    if args.info:
        print_system_info()
        return 0
    
    if args.config:
        print_configuration()
        return 0
    
    if args.check:
        success = check_environment()
        return 0 if success else 1
    
    # Check environment before starting
    if not check_environment():
        return 1
    
    if args.verbose:
        print_system_info()
        print_configuration()
    
    # Run server
    runner = ServerRunner()
    
    try:
        return asyncio.run(runner.run())
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
