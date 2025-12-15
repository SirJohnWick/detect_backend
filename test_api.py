"""Test script for NRC Detection API."""
import requests
import sys
from pathlib import Path


def test_health_check(base_url: str):
    """Test health check endpoint."""
    print("\n=== Testing Health Check ===")
    try:
        response = requests.get(f"{base_url}/api/v1/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False


def test_detection(base_url: str, image_path: str, confidence: float = 0.5):
    """Test detection endpoint."""
    print("\n=== Testing NRC Detection ===")
    try:
        if not Path(image_path).exists():
            print(f"Error: Image not found at {image_path}")
            return False
        
        with open(image_path, "rb") as f:
            files = {"file": f}
            data = {"confidence_threshold": confidence}
            response = requests.post(
                f"{base_url}/api/v1/detect",
                files=files,
                data=data
            )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False


def test_root(base_url: str):
    """Test root endpoint."""
    print("\n=== Testing Root Endpoint ===")
    try:
        response = requests.get(f"{base_url}/api/v1/")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False


def main():
    """Run all tests."""
    base_url = "http://localhost:8000"
    
    print("=" * 50)
    print("NRC Detection API Test Suite")
    print("=" * 50)
    health_ok = test_health_check(base_url)
    root_ok = test_root(base_url)
    detection_ok = True
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        confidence = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
        detection_ok = test_detection(base_url, image_path, confidence)
    else:
        print("\n=== Skipping Detection Test ===")
        print("To test detection, provide image path as argument:")
        print("python test_api.py /path/to/image.jpg [confidence_threshold]")
    
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    print(f"Health Check: {'✓ PASSED' if health_ok else '✗ FAILED'}")
    print(f"Root Endpoint: {'✓ PASSED' if root_ok else '✗ FAILED'}")
    if len(sys.argv) > 1:
        print(f"Detection: {'✓ PASSED' if detection_ok else '✗ FAILED'}")
    
    all_passed = health_ok and root_ok and detection_ok
    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
