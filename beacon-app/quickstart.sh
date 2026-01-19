#!/bin/bash
# Quick Start Script for Beacon Detection System
# Run from the beacon-app directory

set -e

echo "========================================"
echo "Beacon Detection System - Quick Start"
echo "========================================"

# Step 1: Check Python version
echo ""
echo "1. Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   ✓ Python $python_version"

# Step 2: Create virtual environment if needed
if [ ! -d "venv" ]; then
    echo ""
    echo "2. Creating virtual environment..."
    python3 -m venv venv
    echo "   ✓ Virtual environment created"
else
    echo ""
    echo "2. Virtual environment already exists"
fi

# Step 3: Activate venv
echo ""
echo "3. Activating virtual environment..."
source venv/bin/activate
echo "   ✓ Activated"

# Step 4: Install dependencies
echo ""
echo "4. Installing dependencies..."
pip install -q -r requirements.txt
echo "   ✓ Dependencies installed"

# Step 5: Initialize database
if [ ! -f "beacon_system.db" ]; then
    echo ""
    echo "5. Initializing database..."
    python init_sample_data.py
    echo ""
else
    echo ""
    echo "5. Database already exists"
    echo "   (Run 'python init_sample_data.py' to refresh with sample data)"
    echo ""
fi

# Final instructions
echo ""
echo "========================================"
echo "✅ Setup Complete!"
echo "========================================"
echo ""
echo "To start the server, run:"
echo "  python app.py"
echo ""
echo "Then open your browser to:"
echo "  http://localhost:5000"
echo ""
echo "Test the API with:"
echo '  curl -X POST http://localhost:5000/api/beacon-event \'
echo '    -H "Content-Type: application/json" \'
echo '    -d '"'"'{"mac_address":"AA:BB:CC:DD:EE:01","uuid":"550e8400-e29b-41d4-a716-446655440001","gateway_id":"GATEWAY_ENTRANCE","rssi":-48,"timestamp":"2026-01-19T21:51:00"}'"'"
echo ""
echo "========================================"
