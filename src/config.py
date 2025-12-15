"""Configuration settings for the NRC Detection API."""
import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    model_config = {
        "protected_namespaces": (),
        "env_file": ".env",
        "case_sensitive": False,
        "extra": "ignore"  # Ignore extra environment variables like TORCH_LOAD_WEIGHTS_ONLY
    }
    
    app_name: str = "NRC Detection API"
    app_version: str = "1.0.0"
    debug: bool = False
    model_path: str = "nrcDetect.pt"
    confidence_threshold: float = 0.9
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: list = ["*"]


settings = Settings()
