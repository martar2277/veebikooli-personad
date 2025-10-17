#!/bin/bash
# WordPress Integration Setup Script

set -e

echo "==========================================="
echo "Persona Analysis - WordPress Setup"
echo "==========================================="
echo

# Check if we're in the right directory
if [ ! -f "api_server.py" ]; then
    echo "Error: Run this script from the personas project root"
    exit 1
fi

# Step 1: Install Flask dependencies
echo "Step 1: Installing Flask dependencies..."
if [ -d "venv" ]; then
    source venv/bin/activate
fi

pip install flask flask-cors --quiet
echo "✓ Flask dependencies installed"
echo

# Step 2: Check .env file
echo "Step 2: Checking configuration..."
if [ ! -f "config/.env" ]; then
    echo "⚠️  Warning: config/.env not found"
    echo "Creating from template..."
    cp config/.env.example config/.env
    echo "Please edit config/.env and add your API keys"
    exit 0
fi
echo "✓ Configuration file found"
echo

# Step 3: Test API server
echo "Step 3: Testing API server..."
echo "Starting API server in background..."

# Kill any existing API server
pkill -f "api_server.py" 2>/dev/null || true

# Start API server in background
python api_server.py &
API_PID=$!
sleep 3

# Test health endpoint
if curl -s http://localhost:5000/api/health > /dev/null 2>&1; then
    echo "✓ API server is running on port 5000"
else
    echo "✗ API server failed to start"
    kill $API_PID 2>/dev/null || true
    exit 1
fi
echo

# Step 4: Display WordPress plugin info
echo "Step 4: WordPress Plugin Installation"
echo "==========================================="
echo
echo "WordPress plugin location:"
echo "  wordpress-plugin/persona-analysis/"
echo
echo "To install:"
echo "  1. Copy plugin to WordPress:"
echo "     cp -r wordpress-plugin/persona-analysis /path/to/wordpress/wp-content/plugins/"
echo
echo "  2. Activate plugin in WordPress admin:"
echo "     Plugins → Installed Plugins → Persona Analysis System → Activate"
echo
echo "  3. Configure plugin:"
echo "     Persona Analysis → Settings"
echo "     - API Server URL: http://localhost:5000/api"
echo "     - Click 'Test Connection'"
echo "     - Save settings"
echo
echo "  4. Add to your homepage:"
echo "     Edit any page/post and add shortcode:"
echo "     [persona_generator]"
echo
echo "==========================================="
echo

# Ask if user wants to keep API running
echo "API server is running in background (PID: $API_PID)"
read -p "Keep API server running? (y/n): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Stopping API server..."
    kill $API_PID
    echo "✓ API server stopped"
else
    echo "✓ API server running"
    echo
    echo "To stop later, run:"
    echo "  kill $API_PID"
    echo
    echo "Or to run permanently, use systemd service (see WORDPRESS_INTEGRATION.md)"
fi

echo
echo "==========================================="
echo "Setup Complete!"
echo "==========================================="
echo
echo "Next steps:"
echo "  1. Install WordPress plugin (see instructions above)"
echo "  2. Read WORDPRESS_INTEGRATION.md for detailed guide"
echo "  3. Test on your WordPress site"
echo
