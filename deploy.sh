#!/bin/bash

# Service Monitor Deployment Script

# Exit on any error
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root"
   exit 1
fi

# Get the directory where the script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Change to the script directory
cd "$SCRIPT_DIR"

print_status "Starting Service Monitor deployment..."

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3 and try again."
    exit 1
fi

print_status "Python 3 is installed"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    print_warning "pip3 is not installed. Attempting to install..."
    sudo apt update
    sudo apt install -y python3-pip
fi

print_status "pip3 is installed"

# Create a virtual environment
print_status "Creating virtual environment..."
python3 -m venv venv

# Activate the virtual environment
print_status "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
print_status "Upgrading pip..."
pip install --upgrade pip

# Install required packages
print_status "Installing required packages..."
pip install -r requirements.txt

# Create the database
print_status "Initializing database..."
export FLASK_APP=run.py
flask shell <<< "from app import db; db.create_all()"

print_status "Database initialized"

# Create a systemd service file
print_status "Creating systemd service file..."
sudo tee /etc/systemd/system/service-monitor.service > /dev/null <<EOF
[Unit]
Description=Service Monitor Application
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$SCRIPT_DIR
ExecStart=$SCRIPT_DIR/venv/bin/python run.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd daemon
print_status "Reloading systemd daemon..."
sudo systemctl daemon-reload

# Enable the service
print_status "Enabling service-monitor service..."
sudo systemctl enable service-monitor.service

print_status "Service Monitor deployment completed!"

echo ""
print_status "To start the service, run:"
echo "  sudo systemctl start service-monitor"
echo ""
print_status "To check the service status, run:"
echo "  sudo systemctl status service-monitor"
echo ""
print_status "To view logs, run:"
echo "  journalctl -u service-monitor -f"
echo ""
print_status "The application will be accessible at http://localhost:5000"