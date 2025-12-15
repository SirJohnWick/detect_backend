"""NRC Detection Service using YOLOv8."""
import os
import logging
from typing import List, Tuple
import numpy as np
import cv2
from PIL import Image
import warnings

# Set environment variable for PyTorch 2.6+ compatibility before importing torch
os.environ['TORCH_LOAD_WEIGHTS_ONLY'] = '0'

import torch

# Monkey patch torch.load to use weights_only=False for YOLO models
# This is the most reliable solution for PyTorch 2.6+
_original_torch_load = torch.load

def _patched_torch_load(*args, **kwargs):
    """Patched torch.load that defaults to weights_only=False."""
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return _original_torch_load(*args, **kwargs)

torch.load = _patched_torch_load

from ultralytics import YOLO

from ..schemas.detection import Detection

logger = logging.getLogger(__name__)
logger.info("Applied PyTorch 2.6+ compatibility patch for model loading")


class NRCDetectionService:
    """Service for detecting NRC cards in images using YOLOv8."""
    
    def __init__(self, model_path: str):
        """Initialize the detection service.
        
        Args:
            model_path: Path to the YOLO model weights file
        """
        self.model_path = model_path
        self.model = None
        self._load_model()
    
    def _load_model(self) -> None:
        """Load the YOLO model."""
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Model not found: {self.model_path}")
        
        try:
            # For PyTorch 2.6+, we need to handle the weights_only parameter
            # YOLO will handle this internally, but we can set torch settings
            import warnings
            with warnings.catch_warnings():
                warnings.filterwarnings('ignore', category=FutureWarning)
                self.model = YOLO(self.model_path)
            logger.info(f"Successfully loaded model from {self.model_path}")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def is_model_loaded(self) -> bool:
        """Check if model is loaded successfully."""
        return self.model is not None
    
    @staticmethod
    def _pil_to_bgr(image: Image.Image) -> np.ndarray:
        """Convert PIL Image to BGR numpy array for OpenCV.
        
        Args:
            image: PIL Image object
            
        Returns:
            BGR numpy array
        """
        return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    
    def detect(self, image: Image.Image, confidence_threshold: float = 0.5) -> Tuple[bool, List[Detection]]:
        """Detect NRC cards in the provided image.
        
        Args:
            image: PIL Image object
            confidence_threshold: Minimum confidence threshold for detections
            
        Returns:
            Tuple of (is_nrc_detected, list_of_detections)
        """
        if self.model is None:
            raise RuntimeError("Model not loaded")

        img_bgr = self._pil_to_bgr(image)
        results = self.model(img_bgr)
        detections = []
        for r in results:
            if r.boxes is None:
                continue
            
            confs = r.boxes.conf.cpu().numpy() if hasattr(r.boxes.conf, 'cpu') else np.array(r.boxes.conf)
            xyxy = r.boxes.xyxy.cpu().numpy() if hasattr(r.boxes.xyxy, 'cpu') else np.array(r.boxes.xyxy)
            keep = confs >= confidence_threshold
            
            for bbox, conf in zip(xyxy[keep], confs[keep]):
                detections.append(
                    Detection(
                        bbox=bbox.tolist(),
                        confidence=float(conf)
                    )
                )
        
        is_detected = len(detections) > 0
        logger.info(f"Detection complete: {len(detections)} NRC(s) found")
        
        return is_detected, detections
