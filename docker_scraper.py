#!/usr/bin/env python3
"""
Simple Docker scraper script for MCP E-commerce Scraper.
This script handles all Docker operations and MCP communication.
"""

import subprocess
import sys
import time
import json
import os
from pathlib import Path


def run_command(cmd, capture_output=True, shell=True):
    """Run a command and return the result."""
    try:
        result = subprocess.run(
            cmd, 
            shell=shell, 
            capture_output=capture_output, 
            text=True,
            check=True
        )
        return result.stdout.strip() if capture_output else True
    except subprocess.CalledProcessError as e:
        if capture_output:
            print(f"❌ Error: {e.stderr if e.stderr else str(e)}")
        return None


def check_docker():
    """Check if Docker is available."""
    if not run_command("docker --version"):
        print("❌ Docker is not installed or not running")
        return False
    return True


def check_container_running():
    """Check if the MCP scraper container is running."""
    result = run_command('docker ps --filter name=mcp-scraper --format "{{.Status}}"')
    return result and "Up" in result


def start_container():
    """Start the MCP scraper container."""
    print("🚀 Starting MCP Scraper container...")
    
    if not os.path.exists("docker-compose.yml"):
        print("❌ docker-compose.yml not found. Please run this script from the project root.")
        return False
    
    # Start the container
    if not run_command("docker-compose up -d mcp-scraper redis", capture_output=False):
        print("❌ Failed to start container")
        return False
    
    # Wait for container to be ready
    print("⏳ Waiting for container to be ready...")
    for i in range(30):
        if check_container_running():
            print("✅ Container is running!")
            time.sleep(5)  # Give it time to fully initialize
            return True
        time.sleep(2)
    
    print("❌ Container failed to start properly")
    return False


def create_scrape_script(url, format_type, max_products):
    """Create a Python script for scraping using the real scraper."""
    # Use the real_scrape.py script that extracts actual product data
    return f'python /tmp/real_scrape.py "{url}" {format_type} {max_products}'


def scrape_url(url, format_type="csv", max_products=50):
    """Scrape a URL using the Docker container."""
    if not check_docker():
        return False
    
    if not check_container_running():
        print("❌ Container is not running. Starting it now...")
        if not start_container():
            return False
    
    print(f"🕷️ Scraping: {url}")
    print(f"📊 Format: {format_type}")
    print(f"📦 Max products: {max_products}")
    print()
    
    # Ensure real_scrape.py is in the container
    copy_cmd = "docker cp real_scrape.py mcp-scraper:/tmp/real_scrape.py"
    if not run_command(copy_cmd):
        print("⚠️ Warning: Could not copy real_scrape.py (may already exist)")

    # Create the scraping command
    scrape_cmd = create_scrape_script(url, format_type, max_products)

    # Run the scraping command in the container as root (needed for Playwright)
    run_cmd = f"docker exec -u root -it mcp-scraper {scrape_cmd}"
    print("🔄 Running scraping script...")
    success = run_command(run_cmd, capture_output=False)

    if success:
        print("\n📁 Scraping completed! Check the exports directory for results.")
        list_exports()

    return success


def list_exports():
    """List exported files."""
    if not check_container_running():
        print("❌ Container is not running")
        return
    
    print("\n📁 Exported files:")
    result = run_command("docker exec mcp-scraper ls -la /app/exports/")
    if result:
        print(result)
    else:
        print("❌ Could not list files")


def copy_exports(destination="./local-exports"):
    """Copy exported files to local directory."""
    if not check_container_running():
        print("❌ Container is not running")
        return
    
    print(f"📥 Copying exports to {destination}...")
    
    # Create destination directory
    Path(destination).mkdir(exist_ok=True)
    
    # Copy files
    copy_cmd = f"docker cp mcp-scraper:/app/exports/. {destination}/"
    if run_command(copy_cmd):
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


def show_status():
    """Show container status."""
    if check_container_running():
        print("✅ Container is running")
        # Show some basic info
        result = run_command('docker ps --filter name=mcp-scraper --format "table {{.Names}}\\t{{.Status}}\\t{{.Ports}}"')
        if result:
            print(result)
    else:
        print("❌ Container is not running")


def show_logs():
    """Show container logs."""
    print("📋 Container logs (last 50 lines):")
    run_command("docker logs mcp-scraper --tail 50", capture_output=False)


def main():
    """Main function."""
    if len(sys.argv) < 2:
        print("""
🕷️ MCP E-commerce Scraper - Docker Interface

Usage:
  python docker_scraper.py scrape <url> [format] [max_products]
  python docker_scraper.py list
  python docker_scraper.py copy [destination]
  python docker_scraper.py start
  python docker_scraper.py status
  python docker_scraper.py logs

Examples:
  python docker_scraper.py scrape "https://www.mijnijzerwaren.nl/"
  python docker_scraper.py scrape "https://www.mijnijzerwaren.nl/" excel 100
  python docker_scraper.py copy ./my-exports
        """)
        return
    
    command = sys.argv[1].lower()
    
    if command == "scrape":
        if len(sys.argv) < 3:
            print("❌ URL is required for scraping")
            return
        
        url = sys.argv[2]
        format_type = sys.argv[3] if len(sys.argv) > 3 else "csv"
        max_products = int(sys.argv[4]) if len(sys.argv) > 4 else 50
        
        scrape_url(url, format_type, max_products)
        
    elif command == "list":
        list_exports()
        
    elif command == "copy":
        destination = sys.argv[2] if len(sys.argv) > 2 else "./local-exports"
        copy_exports(destination)
        
    elif command == "start":
        start_container()
        
    elif command == "status":
        show_status()
        
    elif command == "logs":
        show_logs()
        
    else:
        print(f"❌ Unknown command: {command}")


if __name__ == "__main__":
    main()
