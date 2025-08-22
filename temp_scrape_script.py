
import asyncio
import sys
import os

# Add the app directory to Python path
sys.path.insert(0, "/app")

async def main():
    try:
        # Import after path is set
        from client.mcp_client import MCPScraperClient
        
        print("🔗 Connecting to MCP server...")
        client = MCPScraperClient()
        await client.connect()
        
        print("🕷️ Starting scraping job...")
        result = await client.scrape_url("https://www.mijnijzerwaren.nl/", "csv", 10)
        
        print("✅ Scraping job submitted successfully!")
        print("📄 Job details:", result)
        
        await client.disconnect()
        print("🔌 Disconnected from MCP server")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
