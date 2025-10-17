#!/bin/bash
# Quick start script for Persona Analysis System

set -e  # Exit on error

echo "=========================================="
echo "Persona Analysis System - Quick Start"
echo "=========================================="
echo

# Check Python version
echo "Checking Python version..."
python3 --version || { echo "Error: Python 3 not found"; exit 1; }
echo

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi
echo

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip > /dev/null
pip install -r requirements.txt > /dev/null
echo "✓ Dependencies installed"
echo

# Check for .env file
if [ ! -f "config/.env" ]; then
    echo "⚠️  Warning: config/.env not found"
    echo "Creating config/.env from template..."
    cp config/.env.example config/.env
    echo
    echo "=========================================="
    echo "ACTION REQUIRED:"
    echo "=========================================="
    echo "Please edit config/.env and add your API keys:"
    echo "  - OPENAI_API_KEY=your_key_here"
    echo "  - GOOGLE_API_KEY=your_key_here"
    echo
    echo "Then run this script again or use:"
    echo "  python cli.py pipeline --limit 10"
    echo
    exit 0
else
    echo "✓ config/.env file found"
fi
echo

# Check if API keys are set
if ! grep -q "OPENAI_API_KEY=sk-" config/.env && ! grep -q "GOOGLE_API_KEY=AI" config/.env; then
    echo "⚠️  Warning: API keys not set in config/.env"
    echo "Please add at least one API key before running"
    echo
    exit 1
fi
echo

# Run a test
echo "=========================================="
echo "Running test with 5 profiles..."
echo "=========================================="
echo
python cli.py pipeline --limit 5

echo
echo "=========================================="
echo "Test complete!"
echo "=========================================="
echo
echo "Next steps:"
echo "  - Review output/ directory for results"
echo "  - Check logs/persona_analysis.log for details"
echo "  - Run full pipeline: python cli.py pipeline"
echo "  - See README.md for more options"
echo
