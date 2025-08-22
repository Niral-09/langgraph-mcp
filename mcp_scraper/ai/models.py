"""Data models for AI attribute extraction."""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, HttpUrl
from enum import Enum


class ProductCategory(str, Enum):
    """Product category enumeration."""
    HARDWARE = "hardware"
    TOOLS = "tools"
    INDUSTRIAL = "industrial"
    GARDEN = "garden"
    CONSTRUCTION = "construction"
    DOOR_HARDWARE = "door_hardware"
    ELECTRONICS = "electronics"
    OTHER = "other"


class Currency(str, Enum):
    """Currency enumeration."""
    EUR = "EUR"
    USD = "USD"
    GBP = "GBP"
    OTHER = "OTHER"


class AvailabilityStatus(str, Enum):
    """Product availability status."""
    IN_STOCK = "in_stock"
    OUT_OF_STOCK = "out_of_stock"
    LIMITED_STOCK = "limited_stock"
    PREORDER = "preorder"
    DISCONTINUED = "discontinued"
    UNKNOWN = "unknown"


class JobStatus(str, Enum):
    """Job status enumeration."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ExtractedAttribute(BaseModel):
    """Individual extracted product attribute."""
    name: str = Field(..., description="Attribute name")
    value: str = Field(..., description="Attribute value")
    confidence: float = Field(default=0.0, ge=0.0, le=1.0, description="Extraction confidence")
    source_element: Optional[str] = Field(default=None, description="Source HTML element")


class PriceInfo(BaseModel):
    """Product pricing information."""
    amount: Optional[float] = Field(default=None, description="Price amount")
    currency: Currency = Field(default=Currency.EUR, description="Price currency")
    original_text: str = Field(..., description="Original price text")
    is_sale: bool = Field(default=False, description="Whether this is a sale price")
    original_price: Optional[float] = Field(default=None, description="Original price if on sale")


class ProductData(BaseModel):
    """Complete product data model."""
    
    # Basic Information
    name: str = Field(..., description="Product name/title")
    description: Optional[str] = Field(default=None, description="Product description")
    brand: Optional[str] = Field(default=None, description="Product brand")
    model: Optional[str] = Field(default=None, description="Product model")
    sku: Optional[str] = Field(default=None, description="Product SKU")
    
    # Pricing
    price: Optional[PriceInfo] = Field(default=None, description="Product price information")
    
    # Categorization
    category: ProductCategory = Field(default=ProductCategory.OTHER, description="Product category")
    subcategory: Optional[str] = Field(default=None, description="Product subcategory")
    tags: List[str] = Field(default_factory=list, description="Product tags")
    
    # Availability
    availability: AvailabilityStatus = Field(default=AvailabilityStatus.UNKNOWN, description="Availability status")
    stock_quantity: Optional[int] = Field(default=None, description="Stock quantity if available")
    
    # Media
    images: List[HttpUrl] = Field(default_factory=list, description="Product image URLs")
    videos: List[HttpUrl] = Field(default_factory=list, description="Product video URLs")
    
    # Specifications
    specifications: List[ExtractedAttribute] = Field(default_factory=list, description="Product specifications")
    features: List[str] = Field(default_factory=list, description="Product features")
    
    # Metadata
    source_url: HttpUrl = Field(..., description="Source URL")
    extraction_timestamp: datetime = Field(default_factory=datetime.now, description="Extraction timestamp")
    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0, description="Overall extraction confidence")
    
    # Raw Data
    raw_html: Optional[str] = Field(default=None, description="Raw HTML content")
    structured_data: Dict[str, Any] = Field(default_factory=dict, description="Structured data (JSON-LD, etc.)")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            HttpUrl: lambda v: str(v),
        }


class ScrapingJob(BaseModel):
    """Scraping job model."""

    job_id: str = Field(..., description="Unique job identifier")
    url: HttpUrl = Field(..., description="Target URL")
    status: JobStatus = Field(default=JobStatus.PENDING, description="Job status")
    created_at: datetime = Field(default_factory=datetime.now, description="Job creation time")
    started_at: Optional[datetime] = Field(default=None, description="Job start time")
    completed_at: Optional[datetime] = Field(default=None, description="Job completion time")
    
    # Results
    products_found: int = Field(default=0, description="Number of products found")
    products_extracted: int = Field(default=0, description="Number of products successfully extracted")
    export_file: Optional[str] = Field(default=None, description="Generated export file path")
    
    # Error handling
    error_message: Optional[str] = Field(default=None, description="Error message if failed")
    retry_count: int = Field(default=0, description="Number of retries attempted")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            HttpUrl: lambda v: str(v),
        }
