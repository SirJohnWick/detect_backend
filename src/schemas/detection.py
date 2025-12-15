"""Pydantic schemas for request and response validation."""
from typing import List, Optional
from pydantic import BaseModel, Field


class Detection(BaseModel):
    """Single detection result."""
    bbox: List[float] = Field(..., description="Bounding box coordinates [x1, y1, x2, y2]")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence score")


class DetectionResponse(BaseModel):
    """Response schema for NRC detection."""
    is_nrc_detected: bool = Field(..., description="Whether NRC card was detected")
    detections: List[Detection] = Field(default_factory=list, description="List of detections")
    message: str = Field(..., description="Response message")
    confidence_threshold: float = Field(..., description="Confidence threshold used")


class HealthResponse(BaseModel):
    """Health check response."""
    model_config = {"protected_namespaces": ()}
    
    status: str = Field(..., description="Service status")
    model_loaded: bool = Field(..., description="Whether the model is loaded successfully")
    model_path: str = Field(..., description="Path to the model file")
    version: str = Field(..., description="API version")


class ErrorResponse(BaseModel):
    """Error response schema."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
