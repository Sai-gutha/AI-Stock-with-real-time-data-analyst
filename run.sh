#!/bin/bash
# Quick start script for Linux/Mac

echo "========================================"
echo "AI-Driven Stock and Crypto Analyst"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
mkdir -p logs
mkdir -p models

# Run the application
echo ""
echo "Starting dashboard..."
echo "Dashboard will be available at http://localhost:8050"
echo ""
python main.py --mode dashboard

