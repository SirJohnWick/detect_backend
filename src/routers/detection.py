"""Health check and detection endpoints."""
import logging
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from PIL import Image
import io

from ..schemas import DetectionResponse, HealthResponse, ErrorResponse
from ..services import NRCDetectionService
from ..config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize detection service (singleton pattern)
detection_service: NRCDetectionService = None


def get_detection_service() -> NRCDetectionService:
    """Get or create detection service instance."""
    global detection_service
    if detection_service is None:
        detection_service = NRCDetectionService(settings.model_path)
    return detection_service


@router.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint to verify service status and model availability.
    
    Returns:
        HealthResponse with service status and model information
    """
    try:
        service = get_detection_service()
        is_loaded = service.is_model_loaded()
        
        return HealthResponse(
            status="healthy" if is_loaded else "unhealthy",
            model_loaded=is_loaded,
            model_path=settings.model_path,
            version=settings.app_version
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            model_loaded=False,
            model_path=settings.model_path,
            version=settings.app_version
        )


@router.post("/detect", response_model=DetectionResponse, tags=["Detection"])
async def detect_nrc(
    file: UploadFile = File(..., description="Image file to detect NRC card"),
    confidence_threshold: float = Query(
        default=None,
        ge=0.0,
        le=1.0,
        description="Confidence threshold for detection (0.0-1.0)"
    )
):
    """
    Detect NRC cards in the uploaded image.
    
    Args:
        file: Image file (PNG, JPG, JPEG, BMP, TIFF)
        confidence_threshold: Optional confidence threshold (defaults to config value)
        
    Returns:
        DetectionResponse with detection results
        
    Raises:
        HTTPException: If file processing or detection fails
    """
    if confidence_threshold is None:
        confidence_threshold = settings.confidence_threshold
    
    allowed_extensions = {"png", "jpg", "jpeg", "bmp", "tiff", "webp"}
    file_ext = file.filename.split(".")[-1].lower() if file.filename else ""
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(allowed_extensions)}"
        )
    
    try:
        # Read and process image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        service = get_detection_service()
        is_detected, detections = service.detect(image, confidence_threshold)
        
        if is_detected:
            message = f"NRC detected: {len(detections)} instance(s) found"
        else:
            message = "No NRC detected in the image"
        
        logger.info(f"Detection request processed: {message}")
        
        return DetectionResponse(
            is_nrc_detected=is_detected,
            detections=detections,
            message=message,
            confidence_threshold=confidence_threshold
        )
        
    except Exception as e:
        logger.error(f"Detection failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Detection failed: {str(e)}"
        )


@router.get("/", tags=["Info"])
async def root():
    """
    Root endpoint with API information.
    
    Returns:
        API information and available endpoints
    """
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": "API for detecting NRC cards in images using YOLOv8",
        "endpoints": {
            "health": "/health - Health check endpoint",
            "detect": "/detect - NRC detection endpoint",
            "docs": "/docs - Interactive API documentation",
            "redoc": "/redoc - Alternative API documentation"
        }
    }
