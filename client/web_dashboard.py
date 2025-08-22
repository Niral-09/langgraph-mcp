"""Web-based dashboard for MCP Scraper."""

import asyncio
import json
from datetime import datetime
from typing import Dict, Any, List, Optional

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

# from .mcp_client import MCPScraperClient  # Not used in simplified dashboard


class WebDashboard:
    """Web-based dashboard for MCP Scraper."""
    
    def __init__(self, mcp_server_url: str = "http://localhost:8000"):
        self.app = FastAPI(title="MCP Scraper Dashboard")
        self.mcp_server_url = mcp_server_url
        self.templates = Jinja2Templates(directory="client/templates")
        self.websocket_connections = []

        # Setup routes
        self._setup_routes()

        # Setup static files (create directory if it doesn't exist)
        import os
        os.makedirs("client/static", exist_ok=True)
        os.makedirs("client/templates", exist_ok=True)
        self.app.mount("/static", StaticFiles(directory="client/static"), name="static")
    
    def _setup_routes(self):
        """Setup FastAPI routes."""
        
        @self.app.on_event("startup")
        async def startup():
            print("🌐 Web dashboard started")

        @self.app.on_event("shutdown")
        async def shutdown():
            print("🛑 Web dashboard stopped")
        
        @self.app.get("/", response_class=HTMLResponse)
        async def dashboard(request: Request):
            """Main dashboard page."""
            # Return a simple HTML page since templates might not exist
            html_content = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>MCP Scraper Dashboard</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
                    .container { max-width: 1200px; margin: 0 auto; }
                    .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 12px; text-align: center; margin-bottom: 30px; }
                    .section { background: white; margin: 20px 0; padding: 30px; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
                    .status { color: #28a745; font-weight: bold; }
                    .info { color: #666; }
                    .form-group { margin: 20px 0; }
                    .form-group label { display: block; margin-bottom: 8px; font-weight: bold; color: #333; }
                    .form-group input, .form-group select { width: 100%; padding: 12px; border: 2px solid #ddd; border-radius: 6px; font-size: 16px; }
                    .form-group input:focus, .form-group select:focus { border-color: #667eea; outline: none; }
                    .btn { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 15px 30px; border: none; border-radius: 6px; font-size: 16px; cursor: pointer; transition: transform 0.2s; }
                    .btn:hover { transform: translateY(-2px); }
                    .btn:disabled { background: #ccc; cursor: not-allowed; transform: none; }
                    .result { margin-top: 20px; padding: 15px; border-radius: 6px; }
                    .result.success { background: #d4edda; border: 1px solid #c3e6cb; color: #155724; }
                    .result.error { background: #f8d7da; border: 1px solid #f5c6cb; color: #721c24; }
                    .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 30px; }
                    @media (max-width: 768px) { .grid { grid-template-columns: 1fr; } }
                    pre { background: #f8f9fa; padding: 15px; border-radius: 6px; overflow-x: auto; }
                    .file-list { background: #f8f9fa; padding: 15px; border-radius: 6px; margin-top: 15px; }
                    .file-item { padding: 8px; margin: 5px 0; background: white; border-radius: 4px; border-left: 4px solid #667eea; }
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🕷️ MCP E-commerce Scraper</h1>
                        <p>Extract product data from any e-commerce website</p>
                        <p class="status">✅ System Ready</p>
                    </div>

                    <div class="grid">
                        <div class="section">
                            <h2>🚀 Start Scraping</h2>
                            <form id="scrapeForm">
                                <div class="form-group">
                                    <label for="url">Website URL:</label>
                                    <input type="url" id="url" name="url" placeholder="https://www.mijnijzerwaren.nl/" required>
                                </div>
                                <div class="form-group">
                                    <label for="format">Export Format:</label>
                                    <select id="format" name="format">
                                        <option value="csv">CSV</option>
                                        <option value="excel">Excel (XLSX)</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label for="maxProducts">Max Products:</label>
                                    <input type="number" id="maxProducts" name="maxProducts" value="50" min="1" max="1000">
                                </div>
                                <button type="submit" class="btn" id="submitBtn">🕷️ Start Scraping</button>
                            </form>
                            <div id="result"></div>
                        </div>

                        <div class="section">
                            <h2>📊 System Status</h2>
                            <p>MCP Server: <span class="status">Running</span></p>
                            <p>Web Dashboard: <span class="status">Active</span></p>
                            <p>Export Directory: <code>/app/exports</code></p>

                            <h3>📁 Recent Files</h3>
                            <div class="file-list" id="fileList">
                                <p class="info">No files yet. Start scraping to see results here.</p>
                            </div>

                            <button class="btn" onclick="refreshFiles()" style="margin-top: 15px;">🔄 Refresh Files</button>
                        </div>
                    </div>

                    <div class="section">
                        <h2>🛠️ Docker Commands</h2>
                        <p>For advanced users, you can also use these Docker commands:</p>

                        <h3>Submit Scraping Job:</h3>
                        <pre>docker exec -it mcp-scraper python -c "
import asyncio
from client.mcp_client import MCPScraperClient

async def scrape():
    client = MCPScraperClient()
    await client.connect()
    result = await client.scrape_url('https://www.mijnijzerwaren.nl/', 'csv', 50)
    print('Job submitted:', result)
    await client.disconnect()

asyncio.run(scrape())
"</pre>

                        <h3>Check Exports:</h3>
                        <pre>docker exec -it mcp-scraper ls -la /app/exports/</pre>

                        <h3>Copy Files from Container:</h3>
                        <pre>docker cp mcp-scraper:/app/exports/ ./local-exports/</pre>
                    </div>
                </div>

                <script>
                    document.getElementById('scrapeForm').addEventListener('submit', async function(e) {
                        e.preventDefault();

                        const submitBtn = document.getElementById('submitBtn');
                        const resultDiv = document.getElementById('result');

                        submitBtn.disabled = true;
                        submitBtn.textContent = '🔄 Processing...';

                        const formData = new FormData(e.target);
                        const data = {
                            url: formData.get('url'),
                            export_format: formData.get('format'),
                            max_products: parseInt(formData.get('maxProducts'))
                        };

                        try {
                            const response = await fetch('/api/scrape', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify(data)
                            });

                            const result = await response.json();

                            if (response.ok) {
                                resultDiv.innerHTML = `
                                    <div class="result success">
                                        <h4>✅ Scraping Instructions</h4>
                                        <p>${result.message}</p>
                                        <p><strong>CLI Command:</strong></p>
                                        <pre>${result.cli_command}</pre>
                                    </div>
                                `;
                            } else {
                                resultDiv.innerHTML = `
                                    <div class="result error">
                                        <h4>❌ Error</h4>
                                        <p>${result.error || 'Unknown error occurred'}</p>
                                    </div>
                                `;
                            }
                        } catch (error) {
                            resultDiv.innerHTML = `
                                <div class="result error">
                                    <h4>❌ Connection Error</h4>
                                    <p>Could not connect to the scraper service.</p>
                                </div>
                            `;
                        }

                        submitBtn.disabled = false;
                        submitBtn.textContent = '🕷️ Start Scraping';
                    });

                    async function refreshFiles() {
                        try {
                            const response = await fetch('/api/files');
                            const data = await response.json();

                            const fileList = document.getElementById('fileList');
                            if (data.files && data.files.length > 0) {
                                fileList.innerHTML = data.files.map(file =>
                                    `<div class="file-item">📄 ${file.name} (${file.size})</div>`
                                ).join('');
                            } else {
                                fileList.innerHTML = '<p class="info">No files found.</p>';
                            }
                        } catch (error) {
                            console.error('Error refreshing files:', error);
                        }
                    }

                    // Auto-refresh files every 30 seconds
                    setInterval(refreshFiles, 30000);

                    // Load files on page load
                    refreshFiles();
                </script>
            </body>
            </html>
            """
            return HTMLResponse(content=html_content)
        
        @self.app.get("/api/jobs")
        async def get_jobs(status: Optional[str] = None, limit: int = 20):
            """Get list of jobs."""
            return JSONResponse({
                "jobs": [],
                "total": 0,
                "message": "Use CLI client for job management: python client/run_client.py jobs"
            })
        
        @self.app.get("/api/jobs/{job_id}")
        async def get_job_status(job_id: str):
            """Get job status."""
            return JSONResponse({
                "job_id": job_id,
                "status": "unknown",
                "message": "Use CLI client for job status: python client/run_client.py status --job-id " + job_id
            })
        
        @self.app.post("/api/scrape")
        async def submit_scrape_job(request: Request):
            """Submit a new scraping job."""
            data = await request.json()
            url = data.get("url", "")
            return JSONResponse({
                "message": f"To scrape {url}, use CLI: python client/run_client.py submit --url '{url}'",
                "cli_command": f"python client/run_client.py submit --url '{url}' --format csv"
            })
        
        @self.app.get("/api/metrics")
        async def get_metrics(metric_type: str = "all"):
            """Get server metrics."""
            return JSONResponse({
                "metrics": {
                    "jobs_total": 0,
                    "jobs_active": 0,
                    "uptime": "0s"
                },
                "message": "Use CLI client for real metrics"
            })
        
        @self.app.get("/api/download/{job_id}")
        async def download_export(job_id: str, format: str = "csv"):
            """Download export file."""
            return JSONResponse({
                "message": f"Check exports directory for job {job_id} files",
                "path": f"./exports/{job_id}.{format}"
            })

        @self.app.get("/api/files")
        async def list_files():
            """List files in exports directory."""
            import os
            import datetime

            exports_dir = "/app/exports" if os.path.exists("/app/exports") else "./exports"

            try:
                if not os.path.exists(exports_dir):
                    return JSONResponse({"files": [], "message": "Exports directory not found"})

                files = []
                for filename in os.listdir(exports_dir):
                    if filename.endswith(('.csv', '.xlsx', '.json')):
                        filepath = os.path.join(exports_dir, filename)
                        stat = os.stat(filepath)
                        files.append({
                            "name": filename,
                            "size": f"{stat.st_size / 1024:.1f} KB",
                            "modified": datetime.datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                        })

                # Sort by modification time (newest first)
                files.sort(key=lambda x: x["modified"], reverse=True)

                return JSONResponse({"files": files})

            except Exception as e:
                return JSONResponse({"files": [], "error": str(e)})
        
        @self.app.websocket("/ws")
        async def websocket_endpoint(websocket: WebSocket):
            """WebSocket endpoint for real-time updates."""
            await websocket.accept()
            self.websocket_connections.append(websocket)

            try:
                while True:
                    # Keep connection alive and handle incoming messages
                    data = await websocket.receive_text()
                    message = json.loads(data)

                    if message.get("type") == "ping":
                        await websocket.send_text(json.dumps({
                            "type": "pong",
                            "message": "Use CLI client for real-time updates"
                        }))

            except WebSocketDisconnect:
                if websocket in self.websocket_connections:
                    self.websocket_connections.remove(websocket)
    
    def run(self, host: str = "0.0.0.0", port: int = 8080):
        """Run the web dashboard."""
        # Run the web server
        uvicorn.run(
            self.app,
            host=host,
            port=port,
            log_level="info"
        )


def main():
    """Main entry point."""
    dashboard = WebDashboard()
    dashboard.run()


if __name__ == "__main__":
    main()
