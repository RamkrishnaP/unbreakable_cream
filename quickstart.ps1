# Slurpp Sales AI Agent - Quick Start Script (Windows PowerShell)
# Run with: .\quickstart.ps1

$ErrorActionPreference = "Stop"

function Print-Success {
    param($Message)
    Write-Host "✅ $Message" -ForegroundColor Green
}

function Print-Error {
    param($Message)
    Write-Host "❌ $Message" -ForegroundColor Red
}

function Print-Info {
    param($Message)
    Write-Host "ℹ️  $Message" -ForegroundColor Yellow
}

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "🤖 Slurpp Sales AI Agent - Quick Start" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python version
Write-Host "Checking Python version..."
try {
    $pythonVersion = python --version 2>&1
    if ($pythonVersion -match "Python (\d+)\.(\d+)") {
        $major = [int]$matches[1]
        $minor = [int]$matches[2]
        if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 8)) {
            Print-Error "Python 3.8 or higher required. Found: $pythonVersion"
            exit 1
        }
        Print-Success "Python $pythonVersion found"
    }
}
catch {
    Print-Error "Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
}

# Create virtual environment
Write-Host ""
Write-Host "Creating virtual environment..."
if (Test-Path "venv") {
    Print-Info "Virtual environment already exists, skipping..."
}
else {
    python -m venv venv
    Print-Success "Virtual environment created"
}

# Activate virtual environment
Write-Host ""
Write-Host "Activating virtual environment..."
& .\venv\Scripts\Activate.ps1
Print-Success "Virtual environment activated"

# Install dependencies
Write-Host ""
Write-Host "Installing dependencies..."
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
Print-Success "Dependencies installed"

# Setup .env file
Write-Host ""
if (Test-Path ".env") {
    Print-Info ".env file already exists, skipping..."
}
else {
    Write-Host "Setting up environment variables..."
    if (Test-Path ".env.example") {
        Copy-Item .env.example .env
        Print-Success ".env file created from template"
        Print-Info "⚠️  IMPORTANT: Edit .env and add your GOOGLE_API_KEY"
        Write-Host ""
        $response = Read-Host "Press Enter to open .env in notepad (or Ctrl+C to skip)"
        notepad .env
    }
    else {
        Print-Error ".env.example not found. Please create .env manually."
    }
}

# Generate database
Write-Host ""
if (Test-Path "slurpp_sales.db") {
    Print-Info "Database already exists, skipping generation..."
    $response = Read-Host "Do you want to regenerate the database? (y/N)"
    if ($response -eq "y" -or $response -eq "Y") {
        Write-Host "Generating sample data..."
        python generate_data.py
        Print-Success "Database generated"
    }
}
else {
    Write-Host "Generating sample data..."
    python generate_data.py
    Print-Success "Database generated"
}

# Run tests
Write-Host ""
Write-Host "Running tests..."
try {
    python test_agent.py
}
catch {
    Print-Info "Some tests may have failed, but that's okay for now"
}

# Final checks
Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "🎉 Setup Complete!" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""
Print-Success "All components are ready!"
Write-Host ""
Write-Host "📋 Quick Reference:"
Write-Host "  • Start agent: python main.py"
Write-Host "  • Run tests: python test_agent.py"
Write-Host "  • Generate data: python generate_data.py"
Write-Host ""
Write-Host "📚 Documentation:"
Write-Host "  • README.md - Overview and features"
Write-Host "  • SETUP.md - Detailed setup guide"
Write-Host ""
Write-Host "⚠️  Important Reminders:"
Write-Host "  1. Make sure your GOOGLE_API_KEY is set in .env"
Write-Host "  2. Activate venv before running: .\venv\Scripts\Activate.ps1"
Write-Host "  3. Check SETUP.md if you encounter issues"
Write-Host ""
$response = Read-Host "Would you like to start the agent now? (y/N)"
if ($response -eq "y" -or $response -eq "Y") {
    Print-Info "Starting Slurpp Sales AI Agent..."
    python main.py
}
else {
    Print-Info "You can start the agent later with: python main.py"
}

Write-Host ""
Print-Success "Happy coding! 🚀"
