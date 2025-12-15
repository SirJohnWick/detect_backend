#!/bin/bash
# Run both FastAPI server and Streamlit UI concurrently

echo "🚀 Starting NRC Detection API with Streamlit UI..."
echo ""
echo "This script will start:"
echo "  1. FastAPI Server on http://localhost:8000"
echo "  2. Streamlit UI on http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop both services"
echo ""

# Start FastAPI server in background
echo "Starting FastAPI server..."
python run.py &
FASTAPI_PID=$!

# Give the server a moment to start
sleep 3

# Start Streamlit app
echo "Starting Streamlit UI..."
streamlit run streamlit_app.py

# Clean up: kill FastAPI server when Streamlit is stopped
kill $FASTAPI_PID 2>/dev/null
echo "All services stopped."
