"""Configuration management for MCP Scraper."""

import os
from typing import Optional, Dict, Any
from pathlib import Path
from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings


class Config(BaseSettings):
    """Application configuration."""
    
    # MCP Server Configuration
    mcp_server_host: str = Field(default="localhost", env="MCP_SERVER_HOST")
    mcp_server_port: int = Field(default=8000, env="MCP_SERVER_PORT")
    mcp_server_name: str = Field(default="mcp-scraper", env="MCP_SERVER_NAME")
    
    # Scraping Configuration
    scraping_delay_min: int = Field(default=1, env="SCRAPING_DELAY_MIN")
    scraping_delay_max: int = Field(default=3, env="SCRAPING_DELAY_MAX")
    scraping_timeout: int = Field(default=30, env="SCRAPING_TIMEOUT")
    scraping_retries: int = Field(default=3, env="SCRAPING_RETRIES")
    max_concurrent_jobs: int = Field(default=5, env="MAX_CONCURRENT_JOBS")
    user_agent: str = Field(
        default="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        env="USER_AGENT"
    )
    
    # AI Configuration
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-3.5-turbo", env="OPENAI_MODEL")
    local_llm_enabled: bool = Field(default=False, env="LOCAL_LLM_ENABLED")
    local_llm_model: str = Field(default="llama2", env="LOCAL_LLM_MODEL")
    ollama_host: str = Field(default="http://localhost:11434", env="OLLAMA_HOST")
    
    # Database Configuration
    database_url: str = Field(default="sqlite:///./mcp_scraper.db", env="DATABASE_URL")
    redis_url: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    
    # Export Configuration
    export_dir: str = Field(default="./exports", env="EXPORT_DIR")
    data_dir: str = Field(default="./data", env="DATA_DIR")
    max_export_files: int = Field(default=100, env="MAX_EXPORT_FILES")
    export_retention_days: int = Field(default=30, env="EXPORT_RETENTION_DAYS")
    
    # Monitoring Configuration
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_dir: str = Field(default="./logs", env="LOG_DIR")
    metrics_enabled: bool = Field(default=True, env="METRICS_ENABLED")
    prometheus_port: int = Field(default=9090, env="PROMETHEUS_PORT")
    enable_ai_extraction: bool = Field(default=False, env="ENABLE_AI_EXTRACTION")
    # Rate Limiting
    rate_limit_requests: int = Field(default=10, env="RATE_LIMIT_REQUESTS")
    rate_limit_window: int = Field(default=60, env="RATE_LIMIT_WINDOW")
    
    # Security
    secret_key: str = Field(default="dev-secret-key", env="SECRET_KEY")
    allowed_hosts: str = Field(default="localhost,127.0.0.1", env="ALLOWED_HOSTS")
    
    # Development
    debug: bool = Field(default=False, env="DEBUG")
    development_mode: bool = Field(default=False, env="DEVELOPMENT_MODE")

    # Web Dashboard Configuration
    web_dashboard_enabled: bool = Field(default=True, env="WEB_DASHBOARD_ENABLED")
    web_dashboard_host: str = Field(default="localhost", env="WEB_DASHBOARD_HOST")
    web_dashboard_port: int = Field(default=8080, env="WEB_DASHBOARD_PORT")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        # Load environment variables from .env file
        load_dotenv()
        super().__init__(**kwargs)
        
        # Ensure required directories exist
        Path(self.export_dir).mkdir(parents=True, exist_ok=True)
        Path(self.data_dir).mkdir(parents=True, exist_ok=True)
        Path(self.log_dir).mkdir(parents=True, exist_ok=True)
    
    @property
    def allowed_hosts_list(self) -> list[str]:
        """Get allowed hosts as a list."""
        return [host.strip() for host in self.allowed_hosts.split(",")]
    
    def get_database_config(self) -> Dict[str, Any]:
        """Get database configuration dictionary."""
        return {
            "url": self.database_url,
            "echo": self.debug,
        }
    
    def get_redis_config(self) -> Dict[str, Any]:
        """Get Redis configuration dictionary."""
        return {
            "url": self.redis_url,
            "decode_responses": True,
        }


# Global configuration instance
config = Config()
