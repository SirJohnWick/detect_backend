# 📚 Codebase Documentation - Complete Architecture Guide

## Table of Contents

1. [Project Overview](#project-overview)
2. [Directory Structure](#directory-structure)
3. [Architecture Pattern](#architecture-pattern)
4. [Core Components](#core-components)
5. [Data Flow](#data-flow)
6. [File Explanations](#file-explanations)
7. [__init__.py Files Explained](#init-files-explained)
8. [How Requests Are Processed](#how-requests-are-processed)

---

## Project Overview

This is a **production-grade FastAPI backend** for NRC (National Registration Card) detection using a YOLOv8 trained model.

**Key Technologies:**

- **FastAPI** - Modern async Python web framework
- **Pydantic** - Data validation and serialization
- **YOLOv8** - Object detection model (Ultralytics)
- **PyTorch** - Deep learning framework
- **OpenCV** - Image processing
- **Uvicorn** - ASGI web server

---

## Directory Structure

```
test_inference_fastapi/
├── src/                          # Main application code (package)
│   ├── __init__.py              # Makes src a Python package
│   ├── main.py                  # FastAPI app entry point
│   ├── config.py                # Configuration management
│   ├── exceptions.py            # Global exception handlers
│   ├── middlewares.py           # Request/response middleware
│   │
│   ├── routers/                 # API endpoint definitions (package)
│   │   ├── __init__.py          # Exports router
│   │   └── detection.py         # Detection & health endpoints
│   │
│   ├── schemas/                 # Pydantic data models (package)
│   │   ├── __init__.py          # Exports schemas
│   │   └── detection.py         # Request/response schemas
│   │
│   └── services/                # Business logic layer (package)
│       ├── __init__.py          # Exports services
│       └── detection_service.py # YOLO model inference logic
│
├── nrcDetect.pt                 # Trained YOLOv8 model weights
├── run.py                       # Application entry point script
├── start.sh                     # Startup script with checks
├── test_api.py                  # API testing script
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── .gitignore                   # Git ignore rules
├── Dockerfile                   # Docker containerization
├── docker-compose.yml           # Docker compose configuration
├── README.md                    # Full technical documentation
├── QUICKSTART.md                # Quick start guide
├── TROUBLESHOOTING.md           # Common issues and solutions
├── SUMMARY.md                   # Complete overview
└── START_HERE.md                # Quick instructions
```

---

## Architecture Pattern

This project uses a **Layered Architecture** combined with **Domain-Driven Design**:

```
┌─────────────────────────────────────────────────────┐
│                    Client/Web                        │
│              (Flutter, Web Browser, cURL)            │
└────────────────────┬────────────────────────────────┘
                     │ HTTP Request
                     ▼
┌─────────────────────────────────────────────────────┐
│              FastAPI Application (main.py)          │
│  - Routing                                           │
│  - CORS Middleware                                   │
│  - Logging Middleware                                │
│  - Exception Handling                                │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│           Routers (routers/detection.py)            │
│  - /api/v1/health      (GET)                        │
│  - /api/v1/detect      (POST)                       │
│  - /api/v1/            (GET)                        │
│  - /                   (GET)                        │
└────────────────────┬────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        ▼                         ▼
┌─────────────────┐    ┌──────────────────┐
│   Validation    │    │   Data Models    │
│  (Pydantic)     │    │    (schemas/)    │
│                 │    │                  │
│ - Detection     │    │ - Detection      │
│ - HealthResp    │    │ - HealthResponse │
│ - ErrorResp     │    │ - ErrorResponse  │
└─────────────────┘    └──────────────────┘
        ▲                         ▲
        │                         │
        └────────────┬────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│         Services (services/detection_service.py)    │
│  - Model Loading                                    │
│  - Image Processing                                 │
│  - Model Inference                                  │
│  - Result Processing                                │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│         External Dependencies                       │
│  - YOLOv8 Model (nrcDetect.pt)                     │
│  - PyTorch                                          │
│  - OpenCV                                           │
│  - Pillow                                           │
└─────────────────────────────────────────────────────┘
```

---

## Core Components

### 1. **Main Application (main.py)**

The entry point for FastAPI. Initializes the app, sets up middleware, and includes routers.

```python
# Key responsibilities:
- Create FastAPI app instance
- Configure CORS for cross-origin requests
- Add logging middleware
- Add exception handlers
- Include routers with prefixes
- Set up API documentation (Swagger, ReDoc)
```

### 2. **Configuration (config.py)**

Manages all application settings using Pydantic BaseSettings.

```python
# Handles:
- App name and version
- Model file path
- Confidence thresholds
- Server host and port
- CORS origins
- Reads from .env file
```

### 3. **Routers (routers/detection.py)**

Defines all API endpoints that clients can call.

```python
# Endpoints:
GET  /               → API info
GET  /health         → Service status check
POST /detect         → Image upload and detection
```

### 4. **Schemas (schemas/detection.py)**

Pydantic models that validate incoming and outgoing data.

```python
# Models:
- Detection         → Single detection bbox + confidence
- DetectionResponse → Detection results with metadata
- HealthResponse    → Health check response
- ErrorResponse     → Error messages
```

### 5. **Services (services/detection_service.py)**

Contains the business logic for YOLO model operations.

```python
# Responsibilities:
- Load YOLOv8 model
- Validate image input
- Run inference (predictions)
- Process and return results
- Handle PyTorch 2.6+ compatibility
```

### 6. **Middleware (middlewares.py)**

Processes requests/responses for logging and monitoring.

```python
# Features:
- Logs all requests
- Measures processing time
- Adds timing headers
- Tracks response status
```

### 7. **Exception Handlers (exceptions.py)**

Converts Python exceptions to structured API error responses.

```python
# Handles:
- Unhandled exceptions
- Returns proper HTTP status codes
- Provides error details
```

---

## Data Flow

### Example 1: Health Check Request

```
1. Client sends: GET /api/v1/health
                      ↓
2. Middleware logs: Request received
                      ↓
3. Router handler: health_check()
                      ↓
4. Get detection service instance
                      ↓
5. Check if model is loaded
                      ↓
6. Return HealthResponse (Pydantic model)
                      ↓
7. FastAPI serializes to JSON
                      ↓
8. Middleware logs: Response 200 OK
                      ↓
9. Client receives: {"status": "healthy", "model_loaded": true, ...}
```

### Example 2: Image Detection Request

```
1. Client sends: POST /api/v1/detect with image file
                      ↓
2. Middleware logs: Request received
                      ↓
3. Router handler: detect_nrc(file, confidence_threshold)
                      ↓
4. Validate file type (PNG, JPG, etc.)
                      ↓
5. Read file and convert to PIL Image
                      ↓
6. Get detection service instance
                      ↓
7. Service converts image to BGR (OpenCV format)
                      ↓
8. Run YOLO model inference
                      ↓
9. Extract bounding boxes and confidence scores
                      ↓
10. Filter by confidence threshold
                      ↓
11. Return DetectionResponse (Pydantic model)
                      ↓
12. FastAPI serializes to JSON
                      ↓
13. Middleware logs: Response 200 OK with timing
                      ↓
14. Client receives: {"is_nrc_detected": true, "detections": [...], ...}
```

---

## File Explanations

### 📄 main.py

**Purpose:** Application factory and configuration

**Key Code:**

```python
# Creates FastAPI app instance
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API for detecting NRC cards in images"
)

# Adds CORS middleware for Flutter/web clients
app.add_middleware(CORSMiddleware, ...)

# Adds custom logging middleware
app.add_middleware(LoggingMiddleware)

# Includes routers with /api/v1 prefix
app.include_router(detection_router, prefix="/api/v1")
```

**Endpoints Registered:**

- `GET /` - Root info (defined in main.py)
- `GET /api/v1/health` - Health check
- `POST /api/v1/detect` - NRC detection
- `GET /api/v1/` - API info
- `GET /docs` - Swagger UI (auto-generated)
- `GET /redoc` - ReDoc (auto-generated)

---

### 📄 config.py

**Purpose:** Configuration management using Pydantic

**Key Features:**

```python
class Settings(BaseSettings):
    # Pydantic automatically:
    # - Reads from .env file
    # - Validates data types
    # - Provides IDE autocomplete
    # - Converts environment variables
  
    model_config = {
        "protected_namespaces": (),
        "env_file": ".env",
        "case_sensitive": False,
        "extra": "ignore"  # Ignores extra env vars like TORCH_LOAD_WEIGHTS_ONLY
    }
```

**How It Works:**

```
.env file (or environment variables)
         ↓
Pydantic reads values
         ↓
Validates types
         ↓
Creates settings object
         ↓
Access via: settings.model_path, settings.port, etc.
```

---

### 📄 routers/detection.py

**Purpose:** Define all API endpoints

**Pattern Used:**

```python
router = APIRouter()  # Create router instance

@router.get("/health")  # Define endpoint
async def health_check():
    # Request validation happens automatically
    # Response validation happens automatically
    return response
```

**Why Separate Routers?**

- Keeps routes organized by domain/feature
- Can have multiple routers (users, items, etc.)
- Routes are included in main.py with prefixes
- Easy to scale: add more routers without cluttering main.py

---

### 📄 schemas/detection.py

**Purpose:** Define request/response data models

**Why Pydantic Models?**

```python
class Detection(BaseModel):
    bbox: List[float]
    confidence: float
```

Benefits:

1. **Type Safety** - Python knows what fields exist
2. **Validation** - Automatically validates data
3. **Serialization** - Converts to JSON
4. **Documentation** - Auto-generates API docs
5. **IDE Support** - Type hints for autocomplete

---

### 📄 services/detection_service.py

**Purpose:** Business logic for model operations

**Key Method: detect()**

```python
def detect(self, image: Image.Image, confidence_threshold: float):
    """
    1. Convert image to model format (BGR)
    2. Run YOLO inference
    3. Extract predictions
    4. Filter by confidence
    5. Return bounding boxes
    """
```

**Why Separate Service?**

- Keep business logic separate from API routes
- Easy to test in isolation
- Can be reused in multiple routes
- Cleaner router code

---

### 📄 middlewares.py

**Purpose:** Process all requests/responses

**What It Does:**

```
Request → LoggingMiddleware → Router → Handler
                                         ↓
Response ← LoggingMiddleware ← Response with timing header
```

**Logged Information:**

- Request method (GET, POST, etc.)
- Request path
- Response status code
- Processing time

---

### 📄 exceptions.py

**Purpose:** Handle errors globally

**Without exception handler:**

```
Unhandled error → Server crash → No response → Client confused
```

**With exception handler:**

```
Unhandled error → Caught globally → Formatted response → Client informed
```

---

## __init__.py Files Explained

### 🎯 What Does __init__.py Do?

In Python 3.3+, `__init__.py` is optional for namespace packages, but it's **still important** for explicit exports and package initialization.

### 📁 src/__init__.py

```python
"""Package initialization."""
from .main import app

__all__ = ["app"]
```

**Purpose:**

- Makes `src/` a Python package
- **Exports the app instance** so you can do: `from src import app`
- Defines what's public: `__all__`

**Why This Matters:**

```python
# Without __init__.py export:
from src.main import app  # Longer import

# With __init__.py export:
from src import app  # Cleaner import
```

---

### 📁 src/routers/__init__.py

```python
"""Router module exports."""
from .detection import router as detection_router

__all__ = ["detection_router"]
```

**Purpose:**

- Makes `routers/` a Python package
- **Exports the router** from detection.py
- Simplifies imports in main.py

**How It's Used:**

```python
# In main.py:
from .routers import detection_router  # Clean import

# Without the export, you'd need:
from .routers.detection import router as detection_router  # Verbose
```

---

### 📁 src/schemas/__init__.py

```python
"""Schema module exports."""
from .detection import Detection, DetectionResponse, HealthResponse, ErrorResponse

__all__ = [
    "Detection",
    "DetectionResponse", 
    "HealthResponse",
    "ErrorResponse",
]
```

**Purpose:**

- Makes `schemas/` a Python package
- **Exports all Pydantic models** for easy access
- Acts as a centralized import point

**Benefits:**

```python
# Easy to import from detection.py:
from ..schemas import DetectionResponse, HealthResponse

# Without __init__.py export, you'd need:
from ..schemas.detection import DetectionResponse, HealthResponse  # Verbose
```

---

### 📁 src/services/__init__.py

```python
"""Service module exports."""
from .detection_service import NRCDetectionService

__all__ = ["NRCDetectionService"]
```

**Purpose:**

- Makes `services/` a Python package
- **Exports the service class**
- Enables consistent imports

**Pattern:**

```python
# In routers/detection.py:
from ..services import NRCDetectionService  # Clean!

# Without export:
from ..services.detection_service import NRCDetectionService  # Verbose
```

---

## Summary of __init__.py

| File                         | Purpose                 | Exports                          |
| ---------------------------- | ----------------------- | -------------------------------- |
| `src/__init__.py`          | Make src a package      | `app` (FastAPI instance)       |
| `src/routers/__init__.py`  | Make routers a package  | `detection_router` (APIRouter) |
| `src/schemas/__init__.py`  | Make schemas a package  | All Pydantic models              |
| `src/services/__init__.py` | Make services a package | `NRCDetectionService`          |

**Key Principle:**

> __init__.py files define the **public API** of each package. They make imports cleaner and document what's meant to be used externally.

---

## How Requests Are Processed

### Step-by-Step Example: POST /api/v1/detect

```
1. CLIENT SENDS REQUEST
   ├─ Method: POST
   ├─ URL: http://localhost:8000/api/v1/detect
   ├─ Body: multipart/form-data
   │   ├─ file: <image.jpg>
   │   └─ confidence_threshold: 0.6
   └─ Headers: Content-Type: multipart/form-data

2. FASTAPI RECEIVES REQUEST
   └─ Uvicorn server listens on port 8000

3. MIDDLEWARE PROCESSING (LoggingMiddleware)
   ├─ Log: "Request: POST /api/v1/detect"
   ├─ Record start time
   └─ Pass to next middleware

4. ROUTING
   ├─ FastAPI matches URL pattern
   ├─ Finds: app.include_router(detection_router, prefix="/api/v1")
   ├─ Strips prefix: /api/v1 → /
   ├─ Looks for: @router.post("/detect")
   └─ Found! → Call detect_nrc()

5. PARAMETER VALIDATION
   ├─ Extract: file (UploadFile)
   ├─ Extract: confidence_threshold (float)
   ├─ Validate: confidence_threshold in range [0.0, 1.0]
   ├─ Validate: file extension is allowed
   └─ If invalid → Return 422 Validation Error

6. HANDLER EXECUTION (detect_nrc function)
   ├─ Read file bytes
   ├─ Convert to PIL Image
   ├─ Call: service.detect(image, confidence_threshold)
   └─ service.detect() in detection_service.py:
       ├─ Convert image to BGR
       ├─ Run YOLO model.predict()
       ├─ Extract bounding boxes
       ├─ Filter by confidence threshold
       └─ Return: (is_detected, detections_list)

7. RESPONSE CREATION
   ├─ Create: DetectionResponse object
   │   ├─ is_nrc_detected: true/false
   │   ├─ detections: [Detection(...), ...]
   │   ├─ message: "NRC detected: X instance(s)"
   │   └─ confidence_threshold: 0.6
   └─ Pydantic validates response data

8. SERIALIZATION
   ├─ DetectionResponse → Python dict
   └─ Python dict → JSON string

9. MIDDLEWARE RESPONSE PROCESSING (LoggingMiddleware)
   ├─ Calculate: process_time = end_time - start_time
   ├─ Log: "Response: POST /api/v1/detect Status: 200 Duration: 0.1234s"
   └─ Add header: "X-Process-Time: 0.1234"

10. HTTP RESPONSE SENT TO CLIENT
    ├─ Status: 200 OK
    ├─ Headers:
    │   ├─ Content-Type: application/json
    │   ├─ X-Process-Time: 0.1234
    │   └─ others...
    └─ Body (JSON):
        {
          "is_nrc_detected": true,
          "detections": [
            {"bbox": [100, 200, 450, 600], "confidence": 0.95}
          ],
          "message": "NRC detected: 1 instance(s) found",
          "confidence_threshold": 0.6
        }

11. CLIENT RECEIVES RESPONSE
    ├─ Parse JSON
    ├─ Check status (200)
    ├─ Use data (is_nrc_detected, detections)
    └─ Display results to user
```

---

## Request Flow Diagram

```
┌─────────────────────────────────────────────────────────┐
│                   CLIENT (Flutter App)                  │
│                                                         │
│    Calls: POST /api/v1/detect with image file          │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP Request
                     ▼
┌─────────────────────────────────────────────────────────┐
│                  UVICORN SERVER                         │
│              (Listening on port 8000)                   │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│          LOGGING MIDDLEWARE (middlewares.py)            │
│  ▼                                                      │
│  Log incoming request                                   │
│  Record start time                                      │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│           FASTAPI ROUTER (main.py)                      │
│  ▼                                                      │
│  Match: POST /api/v1/detect                            │
│  Call: routers.detection.detect_nrc()                  │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│       ROUTE HANDLER (routers/detection.py)              │
│  ▼                                                      │
│  1. Validate file type                                 │
│  2. Convert bytes to PIL Image                         │
│  3. Call: detection_service.detect()                   │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│    SERVICE BUSINESS LOGIC (services/detection_service)  │
│  ▼                                                      │
│  1. Convert PIL Image → BGR (OpenCV format)            │
│  2. Run: YOLO model inference                          │
│  3. Extract: bounding boxes, confidence scores         │
│  4. Filter: by confidence threshold                    │
│  5. Return: (bool, List[Detection])                    │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│      DATA VALIDATION (schemas/detection.py)             │
│  ▼                                                      │
│  Create: DetectionResponse object                      │
│  Pydantic validates all fields                         │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│        SERIALIZATION (FastAPI automatic)                │
│  ▼                                                      │
│  DetectionResponse object → JSON string                │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│        LOGGING MIDDLEWARE RESPONSE (middlewares.py)     │
│  ▼                                                      │
│  Log: response status, duration                        │
│  Add: X-Process-Time header                            │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP Response (200 OK)
                     ▼
┌─────────────────────────────────────────────────────────┐
│              CLIENT (Flutter App)                       │
│                                                         │
│  Receives JSON:                                        │
│  {                                                     │
│    "is_nrc_detected": true,                           │
│    "detections": [...],                               │
│    "message": "NRC detected: 1 instance(s) found",    │
│    "confidence_threshold": 0.6                        │
│  }                                                     │
└─────────────────────────────────────────────────────────┘
```

---

## Key Design Patterns Used

### 1. **Singleton Pattern (Detection Service)**

```python
# First call: creates service
service = get_detection_service()

# Subsequent calls: returns same instance
service = get_detection_service()  # Same object, not recreated
```

**Why?** Loading the model is expensive. Create it once, reuse it.

---

### 2. **Dependency Injection Pattern**

```python
# Instead of hardcoding:
# service = NRCDetectionService("nrcDetect.pt")

# We inject config:
def get_detection_service() -> NRCDetectionService:
    return NRCDetectionService(settings.model_path)
```

**Why?** Easy to change configuration without changing code.

---

### 3. **Layered Architecture**

```
Routes (API Endpoints)
    ↓
Schemas (Data Validation)
    ↓
Services (Business Logic)
    ↓
External Dependencies (Model, Libraries)
```

**Why?** Each layer has a single responsibility. Easy to test and maintain.

---

### 4. **Configuration as Code**

```python
# Instead of hardcoding values in code:
# model_path = "nrcDetect.pt"

# Use settings object:
model_path = settings.model_path
```

**Why?** Change configuration without changing code.

---

## Testing the Routes

### Test Root Endpoint

```bash
curl http://localhost:8000/

# Response:
{
  "name": "NRC Detection API",
  "version": "1.0.0",
  "description": "API for detecting NRC cards in images using YOLOv8",
  "endpoints": {
    "root": "/ - This endpoint",
    "health": "/api/v1/health - Health check endpoint",
    "detect": "/api/v1/detect - NRC detection endpoint",
    "docs": "/docs - Interactive API documentation (Swagger)",
    "redoc": "/redoc - Alternative API documentation (ReDoc)"
  }
}
```

### Test Versioned Root

```bash
curl http://localhost:8000/api/v1/

# Response:
{
  "name": "NRC Detection API",
  "version": "1.0.0",
  "description": "API for detecting NRC cards in images using YOLOv8",
  "endpoints": {
    "health": "/health - Health check endpoint",
    "detect": "/detect - NRC detection endpoint",
    "docs": "/docs - Interactive API documentation",
    "redoc": "/redoc - Alternative API documentation"
  }
}
```

---

## Summary

### Project Structure

- **Organized** into logical packages (routers, schemas, services)
- **Scalable** - easy to add new routes, schemas, services
- **Maintainable** - separation of concerns
- **Testable** - each layer can be tested independently

### __init__.py Files

- **Make directories Python packages**
- **Export public APIs**
- **Simplify imports**
- **Document intended usage**

### Data Flow

1. Client sends HTTP request
2. Middleware logs request
3. Router matches endpoint
4. Handler validates and processes
5. Service performs business logic
6. Schemas validate response
7. Response serialized to JSON
8. Middleware logs response
9. Client receives HTTP response

### Best Practices Applied

- ✅ Layered architecture
- ✅ Separation of concerns
- ✅ Configuration management
- ✅ Error handling
- ✅ Logging and monitoring
- ✅ Type hints for IDE support
- ✅ Comprehensive documentation
- ✅ Production-ready patterns

---

This codebase is built to be **maintainable**, **scalable**, and **production-ready**! 🚀
