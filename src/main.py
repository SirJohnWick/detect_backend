"""Main FastAPI application entry point."""
import os
import logging

# Set PyTorch 2.6+ compatibility before any torch imports
os.environ['TORCH_LOAD_WEIGHTS_ONLY'] = '0'

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import detection_router
from .middlewares import LoggingMiddleware
from .exceptions import global_exception_handler


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API for detecting NRC cards in images using YOLOv8 model",
    docs_url="/docs",
    redoc_url="/redoc",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(LoggingMiddleware)
app.add_exception_handler(Exception, global_exception_handler)

# Add root endpoint
@app.get("/", tags=["Info"])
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
            "root": "/ - This endpoint",
            "health": "/api/v1/health - Health check endpoint",
            "detect": "/api/v1/detect - NRC detection endpoint",
            "docs": "/docs - Interactive API documentation (Swagger)",
            "redoc": "/redoc - Alternative API documentation (ReDoc)"
        }
    }

# Include versioned API routes
app.include_router(detection_router, prefix="/api/v1")
logger.info(f"Starting {settings.app_name} v{settings.app_version}")
