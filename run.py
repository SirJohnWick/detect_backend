"""Run the FastAPI application."""
import os

# Set PyTorch 2.6+ compatibility before any imports
os.environ['TORCH_LOAD_WEIGHTS_ONLY'] = '0'

import uvicorn
from src.config import settings

if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )
