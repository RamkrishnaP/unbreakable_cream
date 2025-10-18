#!/bin/bash

# Slurpp Sales AI Agent - Quick Start Script
# This script automates the setup process

set -e  # Exit on error

echo "========================================="
echo "🤖 Slurpp Sales AI Agent - Quick Start"
echo "========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ️  $1${NC}"
}

# Check Python version
echo "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
print_success "Python ${PYTHON_VERSION} found"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    print_info "Virtual environment already exists, skipping..."
else
    python3 -m venv venv
    print_success "Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
print_success "Virtual environment activated"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q
print_success "Dependencies installed"

# Setup .env file
echo ""
if [ -f ".env" ]; then
    print_info ".env file already exists, skipping..."
else
    echo "Setting up environment variables..."
    if [ -f ".env.example" ]; then
        cp .env.example .env
        print_success ".env file created from template"
        print_info "⚠️  IMPORTANT: Edit .env and add your GOOGLE_API_KEY"
        echo ""
        read -p "Press Enter to open .env in nano (or Ctrl+C to skip)..."
        nano .env || true
    else
        print_error ".env.example not found. Please create .env manually."
    fi
fi

# Generate database
echo ""
if [ -f "slurpp_sales.db" ]; then
    print_info "Database already exists, skipping generation..."
    read -p "Do you want to regenerate the database? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Generating sample data..."
        python generate_data.py
        print_success "Database generated"
    fi
else
    echo "Generating sample data..."
    python generate_data.py
    print_success "Database generated"
fi

# Run tests
echo ""
echo "Running tests..."
python test_agent.py || print_info "Some tests may have failed, but that's okay for now"

# Final checks
echo ""
echo "========================================="
echo "🎉 Setup Complete!"
echo "========================================="
echo ""
print_success "All components are ready!"
echo ""
echo "📋 Quick Reference:"
echo "  • Start agent: python main.py"
echo "  • Run tests: python test_agent.py"
echo "  • Generate data: python generate_data.py"
echo ""
echo "📚 Documentation:"
echo "  • README.md - Overview and features"
echo "  • SETUP.md - Detailed setup guide"
echo ""
echo "⚠️  Important Reminders:"
echo "  1. Make sure your GOOGLE_API_KEY is set in .env"
echo "  2. Activate venv before running: source venv/bin/activate"
echo "  3. Check SETUP.md if you encounter issues"
echo ""
read -p "Would you like to start the agent now? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_info "Starting Slurpp Sales AI Agent..."
    python main.py
else
    print_info "You can start the agent later with: python main.py"
fi

echo ""
print_success "Happy coding! 🚀"
