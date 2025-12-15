#!/bin/bash

# Startup script for NRC Detection API
# This script sets necessary environment variables and starts the server

echo "========================================"
echo "NRC Detection API - Startup"
echo "========================================"

# Set PyTorch 2.6+ compatibility
export TORCH_LOAD_WEIGHTS_ONLY=0

# Check if virtual environment is activated
if [[ -z "$VIRTUAL_ENV" ]] && [[ -z "$CONDA_DEFAULT_ENV" ]]; then
    echo "❌ Error: No virtual environment detected!"
    echo ""
    echo "   Please activate your environment first:"
    echo "   For conda: conda activate fastapi_dinger"
    echo "   For venv: source venv/bin/activate"
    echo ""
    echo "   Then run this script again: ./start.sh"
    exit 1
elif [[ "$CONDA_DEFAULT_ENV" == "base" ]]; then
    echo "❌ Error: You are in the 'base' conda environment!"
    echo ""
    echo "   Please activate the correct environment:"
    echo "   conda activate fastapi_dinger"
    echo ""
    echo "   Then run this script again: ./start.sh"
    exit 1
fi

echo "✓ Environment: ${CONDA_DEFAULT_ENV:-${VIRTUAL_ENV}}"

# Check if model file exists
if [[ ! -f "nrcDetect.pt" ]]; then
    echo "❌ Error: Model file 'nrcDetect.pt' not found!"
    echo "   Please ensure the model file is in the project directory"
    exit 1
fi

echo "✓ Model file found: nrcDetect.pt"

# Check if requirements are installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "❌ Error: FastAPI not installed"
    echo "   Please install dependencies: pip install -r requirements.txt"
    exit 1
fi

echo "✓ Dependencies check passed"
echo ""
echo "Starting server..."
echo "========================================"
echo ""

# Start the server
python run.py
