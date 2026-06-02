#!/bin/bash
# AURIX Brain Server - Development Startup Script for Linux/Mac

echo "======================================"
echo "  AURIX Brain Server - Development"
echo "======================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    exit 1
fi

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo ""
fi

# Activate venv
echo "Activating virtual environment..."
source venv/bin/activate
echo ""

# Install/update requirements
echo "Installing dependencies..."
pip install -r requirements.txt
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "NOTE: Please edit .env file with your configuration"
    echo ""
fi

# Initialize database
echo "Initializing database..."
python -c "from brain_server import app, init_db; init_db()"
echo ""

# Start server
echo "======================================"
echo "Starting AURIX Brain Server..."
echo "Server: http://localhost:5000"
echo "Dashboard: http://localhost:5000/Aurix%20Dashboard.htm"
echo "Health Check: http://localhost:5000/api/health"
echo "======================================"
echo ""

python brain_server.py
