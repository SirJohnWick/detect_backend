#!/usr/bin/env python3
"""
Quick start script for running the NRC Detection API with Streamlit UI.
This script ensures all dependencies are installed and starts both services.
"""

import subprocess
import sys
import time
import os
from pathlib import Path


def check_python_version():
    """Check if Python version is 3.8 or higher."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        sys.exit(1)
    print(f"✅ Python version: {sys.version.split()[0]}")


def check_streamlit_installed():
    """Check if Streamlit is installed."""
    try:
        import streamlit
        print(f"✅ Streamlit installed: {streamlit.__version__}")
        return True
    except ImportError:
        print("⚠️  Streamlit not found. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "streamlit"], check=True)
        print("✅ Streamlit installed successfully")
        return True


def check_required_files():
    """Check if required files exist."""
    required_files = {
        "run.py": "FastAPI entry point",
        "streamlit_app.py": "Streamlit UI",
        "nrcDetect.pt": "YOLO model weights",
        "src/config.py": "Configuration"
    }
    
    missing_files = []
    for file, description in required_files.items():
        if not Path(file).exists():
            missing_files.append(f"  - {file}: {description}")
    
    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(file)
        sys.exit(1)
    
    print("✅ All required files found")


def start_fastapi_server():
    """Start the FastAPI server in a subprocess."""
    print("\n🚀 Starting FastAPI server...")
    print("   Server will run on: http://localhost:8000")
    print("   API Docs: http://localhost:8000/docs")
    
    process = subprocess.Popen(
        [sys.executable, "run.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Give server time to start
    time.sleep(3)
    
    if process.poll() is not None:
        print("❌ Failed to start FastAPI server")
        stdout, stderr = process.communicate()
        print(f"Error: {stderr}")
        sys.exit(1)
    
    print("✅ FastAPI server started successfully")
    return process


def start_streamlit_app():
    """Start the Streamlit app."""
    print("\n🎨 Starting Streamlit UI...")
    print("   UI will open in your browser at: http://localhost:8501")
    
    try:
        subprocess.run(
            ["streamlit", "run", "streamlit_app.py"],
            check=False
        )
    except KeyboardInterrupt:
        print("\n\n⚠️  Stopping services...")


def main():
    """Main entry point."""
    print("=" * 60)
    print("  NRC Detection API - Frontend & Backend Setup")
    print("=" * 60)
    
    # Check prerequisites
    print("\n📋 Checking prerequisites...")
    check_python_version()
    check_streamlit_installed()
    check_required_files()
    
    print("\n" + "=" * 60)
    print("  All checks passed! Starting services...")
    print("=" * 60)
    
    # Start FastAPI server
    fastapi_process = start_fastapi_server()
    
    try:
        # Start Streamlit app
        start_streamlit_app()
    finally:
        # Cleanup
        print("\n🧹 Cleaning up...")
        fastapi_process.terminate()
        try:
            fastapi_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            fastapi_process.kill()
        print("✅ All services stopped")


if __name__ == "__main__":
    main()
