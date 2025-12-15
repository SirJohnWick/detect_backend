# NRC Detection FastAPI Backend

A production-ready FastAPI backend service for detecting NRC (National Registration Card) in images using YOLOv8 model.

## Features

- ✅ **NRC Detection**: Detect NRC cards in uploaded images
- ✅ **Health Check**: Monitor service and model status
- ✅ **Auto Documentation**: Interactive API docs with Swagger UI and ReDoc
- ✅ **CORS Support**: Configure cross-origin resource sharing
- ✅ **Logging**: Request/response logging with processing time
- ✅ **Error Handling**: Structured error responses
- ✅ **Configurable**: Environment-based configuration

## Project Structure

```
test_inference_fastapi/
├── src/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration settings
│   ├── exceptions.py        # Custom exception handlers
│   ├── middlewares.py       # Custom middleware
│   ├── routers/
│   │   ├── __init__.py
│   │   └── detection.py     # Detection endpoints
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── detection.py     # Pydantic schemas
│   └── services/
│       ├── __init__.py
│       └── detection_service.py  # Detection logic
├── nrcDetect.pt             # Trained YOLOv8 model
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variables example
├── run.py                   # Application runner
└── README.md               # This file
```

## Installation

1. **Clone or navigate to the project directory**

2. **Create a virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables** (optional)
```bash
cp .env.example .env
# Edit .env with your settings
```

## Running the Server

### Method 1: Using the run script
```bash
python run.py
```

### Method 2: Using uvicorn directly
```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

The server will start at `http://localhost:8000`

## API Endpoints

### 1. Health Check
**GET** `/api/v1/health`

Check if the service and model are running properly.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_path": "nrcDetect.pt",
  "version": "1.0.0"
}
```

### 2. NRC Detection
**POST** `/api/v1/detect`

Detect NRC cards in an uploaded image.

**Parameters:**
- `file` (required): Image file (PNG, JPG, JPEG, BMP, TIFF, WEBP)
- `confidence_threshold` (optional): Detection confidence threshold (0.0-1.0, default: 0.5)

**Response:**
```json
{
  "is_nrc_detected": true,
  "detections": [
    {
      "bbox": [100.5, 200.3, 450.2, 600.8],
      "confidence": 0.95
    }
  ],
  "message": "NRC detected: 1 instance(s) found",
  "confidence_threshold": 0.5
}
```

### 3. Root Info
**GET** `/api/v1/`

Get API information and available endpoints.

### 4. Interactive Documentation
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Usage Examples

### cURL
```bash
# Health check
curl http://localhost:8000/api/v1/health

# Detect NRC in image
curl -X POST http://localhost:8000/api/v1/detect \
  -F "file=@/path/to/image.jpg" \
  -F "confidence_threshold=0.6"
```

### Python
```python
import requests

# Health check
response = requests.get("http://localhost:8000/api/v1/health")
print(response.json())

# Detect NRC
with open("image.jpg", "rb") as f:
    files = {"file": f}
    data = {"confidence_threshold": 0.6}
    response = requests.post(
        "http://localhost:8000/api/v1/detect",
        files=files,
        data=data
    )
    print(response.json())
```

### Flutter (Dart)
```dart
import 'package:http/http.dart' as http;
import 'dart:convert';

// Health check
Future<void> checkHealth() async {
  final response = await http.get(
    Uri.parse('http://localhost:8000/api/v1/health'),
  );
  print(jsonDecode(response.body));
}

// Detect NRC
Future<void> detectNRC(String imagePath) async {
  var request = http.MultipartRequest(
    'POST',
    Uri.parse('http://localhost:8000/api/v1/detect'),
  );
  
  request.files.add(await http.MultipartFile.fromPath('file', imagePath));
  request.fields['confidence_threshold'] = '0.6';
  
  var response = await request.send();
  var responseData = await response.stream.bytesToString();
  print(jsonDecode(responseData));
}
```

## Configuration

Edit `.env` file or environment variables:

- `APP_NAME`: Application name
- `APP_VERSION`: API version
- `DEBUG`: Enable debug mode (true/false)
- `MODEL_PATH`: Path to YOLO model file
- `CONFIDENCE_THRESHOLD`: Default confidence threshold
- `HOST`: Server host (default: 0.0.0.0)
- `PORT`: Server port (default: 8000)
- `CORS_ORIGINS`: Allowed CORS origins (comma-separated or *)

## Model Information

The service uses a YOLOv8 model (`nrcDetect.pt`) trained specifically for NRC card detection. Make sure the model file is in the project root directory or update the `MODEL_PATH` in your configuration.

## Production Deployment

For production deployment, consider:

1. **Use a production ASGI server** (already using Uvicorn)
2. **Set proper CORS origins** (not `["*"]`)
3. **Enable HTTPS** with reverse proxy (nginx/traefik)
4. **Set DEBUG=False**
5. **Use environment variables** for sensitive config
6. **Add authentication** if needed
7. **Set up monitoring** and logging aggregation
8. **Use Docker** for containerization

## Troubleshooting

**Model not found error:**
- Ensure `nrcDetect.pt` is in the correct location
- Check `MODEL_PATH` configuration

**Import errors:**
- Make sure all dependencies are installed: `pip install -r requirements.txt`

**Port already in use:**
- Change the port in `.env` or use a different port when running

## License

[Add your license information here]
