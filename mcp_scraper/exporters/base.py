"""Base exporter class."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pathlib import Path

from ..ai.models import ProductData


class BaseExporter(ABC):
    """Base class for data exporters."""
    
    def __init__(self, output_dir: str = "exports"):
        """Initialize exporter with output directory."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    @abstractmethod
    async def export(
        self,
        products: List[ProductData],
        filename: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Export products to file.
        
        Args:
            products: List of product data to export
            filename: Optional filename (will generate if not provided)
            **kwargs: Additional export options
            
        Returns:
            Path to exported file
        """
        pass
    
    def _generate_filename(self, extension: str, prefix: str = "products") -> str:
        """Generate a unique filename with timestamp."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{prefix}_{timestamp}.{extension}"
    
    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename for filesystem compatibility."""
        import re
        # Remove or replace invalid characters
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        return filename.strip()
