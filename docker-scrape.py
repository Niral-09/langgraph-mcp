#!/usr/bin/env python3
"""
Docker-based scraping script for MCP E-commerce Scraper.
This script allows you to easily scrape websites using the Docker container.
"""

import argparse
import subprocess
import sys
import os
import time
import json
from pathlib import Path


def run_docker_command(command, capture_output=True):
    """Run a docker command and return the result."""
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            capture_output=capture_output, 
            text=True,
            check=True
        )
        return result.stdout if capture_output else None
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running command: {command}")
        print(f"Error: {e.stderr if e.stderr else e}")
        return None


def check_container_status():
    """Check if the MCP scraper container is running."""
    result = run_docker_command("docker ps --filter name=mcp-scraper --format '{{.Status}}'")
    if result and "Up" in result:
        return True
    return False


def start_container():
    """Start the MCP scraper container."""
    print("🚀 Starting MCP Scraper container...")
    
    # Check if docker-compose.yml exists
    if not os.path.exists("docker-compose.yml"):
        print("❌ docker-compose.yml not found. Please run this script from the project root.")
        return False
    
    # Start the container
    result = run_docker_command("docker-compose up -d mcp-scraper redis", capture_output=False)
    
    # Wait for container to be ready
    print("⏳ Waiting for container to be ready...")
    for i in range(30):
        if check_container_status():
            print("✅ Container is running!")
            time.sleep(5)  # Give it a bit more time to fully initialize
            return True
        time.sleep(2)
    
    print("❌ Container failed to start properly")
    return False


def scrape_url(url, format_type="csv", max_products=50):
    """Scrape a URL using the Docker container."""
    if not check_container_status():
        print("❌ Container is not running. Starting it now...")
        if not start_container():
            return False
    
    print(f"🕷️ Scraping {url}...")
    print(f"📊 Format: {format_type}, Max products: {max_products}")
    
    # Create the Python script to run inside the container
    script = f'''
import asyncio
import sys
import os
sys.path.append("/app")

from client.mcp_client import MCPScraperClient

async def scrape():
    try:
        client = MCPScraperClient()
        await client.connect()
        
        print("🔗 Connected to MCP server")
        result = await client.scrape_url("{url}", "{format_type}", {max_products})
        print("✅ Scraping job submitted successfully!")
        print("📄 Result:", result)
        
        await client.disconnect()
        return True
    except Exception as e:
        print(f"❌ Error: {{e}}")
        return False

success = asyncio.run(scrape())
sys.exit(0 if success else 1)
'''
    
    # Write script to a temporary file
    script_path = "/tmp/scrape_script.py"
    with open(script_path, "w") as f:
        f.write(script)
    
    # Copy script to container and run it
    copy_cmd = f"docker cp {script_path} mcp-scraper:/tmp/scrape_script.py"
    run_cmd = "docker exec -it mcp-scraper python /tmp/scrape_script.py"
    
    if run_docker_command(copy_cmd):
        result = run_docker_command(run_cmd, capture_output=False)
        
        # Clean up
        os.remove(script_path)
        run_docker_command("docker exec mcp-scraper rm -f /tmp/scrape_script.py")
        
        return True
    
    return False


def list_exports():
    """List exported files from the container."""
    if not check_container_status():
        print("❌ Container is not running")
        return
    
    print("📁 Listing exported files...")
    result = run_docker_command("docker exec mcp-scraper ls -la /app/exports/")
    if result:
        print(result)
    else:
        print("❌ Could not list files")


def copy_exports(destination="./exports"):
    """Copy exported files from container to local directory."""
    if not check_container_status():
        print("❌ Container is not running")
        return
    
    print(f"📥 Copying exports to {destination}...")
    
    # Create destination directory
    Path(destination).mkdir(exist_ok=True)
    
    # Copy files
    copy_cmd = f"docker cp mcp-scraper:/app/exports/. {destination}/"
    if run_docker_command(copy_cmd):
        print(f"✅ Files copied to {destination}")
        
        # List copied files
        try:
            files = list(Path(destination).glob("*"))
            if files:
                print("\n📄 Copied files:")
                for file in files:
                    if file.is_file():
                        size = file.stat().st_size / 1024
                        print(f"  - {file.name} ({size:.1f} KB)")
            else:
                print("ℹ️ No files found to copy")
        except Exception as e:
            print(f"⚠️ Could not list copied files: {e}")
    else:
        print("❌ Failed to copy files")


def show_logs():
    """Show container logs."""
    print("📋 Container logs:")
    run_docker_command("docker logs mcp-scraper --tail 50", capture_output=False)


def main():
    parser = argparse.ArgumentParser(description="MCP E-commerce Scraper Docker Interface")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Scrape command
    scrape_parser = subparsers.add_parser("scrape", help="Scrape a website")
    scrape_parser.add_argument("url", help="URL to scrape")
    scrape_parser.add_argument("--format", choices=["csv", "excel"], default="csv", help="Export format")
    scrape_parser.add_argument("--max-products", type=int, default=50, help="Maximum products to extract")
    
    # List exports command
    subparsers.add_parser("list", help="List exported files")
    
    # Copy exports command
    copy_parser = subparsers.add_parser("copy", help="Copy exported files to local directory")
    copy_parser.add_argument("--destination", default="./local-exports", help="Destination directory")
    
    # Start container command
    subparsers.add_parser("start", help="Start the container")
    
    # Status command
    subparsers.add_parser("status", help="Check container status")
    
    # Logs command
    subparsers.add_parser("logs", help="Show container logs")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    if args.command == "scrape":
        scrape_url(args.url, args.format, args.max_products)
    elif args.command == "list":
        list_exports()
    elif args.command == "copy":
        copy_exports(args.destination)
    elif args.command == "start":
        start_container()
    elif args.command == "status":
        if check_container_status():
            print("✅ Container is running")
        else:
            print("❌ Container is not running")
    elif args.command == "logs":
        show_logs()


if __name__ == "__main__":
    main()
