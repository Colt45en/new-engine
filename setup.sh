#!/bin/bash
# Quick start script for World Engine IDE

echo "🚀 World Engine IDE - Quick Start Script"
echo "========================================="
echo ""

# Check if we're in the right directory
if [ ! -f "SETUP.md" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    echo "   Current: $(pwd)"
    echo "   Expected: c:/Users/colte/new-engine"
    exit 1
fi

echo "✅ Found project root"
echo ""

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check dependencies
echo "📋 Checking dependencies..."
echo ""

# Check Python
if command_exists python; then
    PYTHON_VERSION=$(python --version 2>&1 | grep -oE "[0-9]+\.[0-9]+")
    echo "✅ Python $PYTHON_VERSION found"
else
    echo "❌ Python not found. Please install Python 3.9+"
    exit 1
fi

# Check Node.js
if command_exists node; then
    NODE_VERSION=$(node --version)
    echo "✅ Node.js $NODE_VERSION found"
else
    echo "❌ Node.js not found. Please install Node.js 14+"
    exit 1
fi

# Check npm
if command_exists npm; then
    NPM_VERSION=$(npm --version)
    echo "✅ npm $NPM_VERSION found"
else
    echo "❌ npm not found. Please install npm"
    exit 1
fi

echo ""
echo "📦 Setting up backend..."
echo ""

# Setup backend
if [ ! -d "backend/venv" ]; then
    echo "Creating Python virtual environment..."
    cd backend
    python -m venv venv
    
    # Activate and install
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
        echo "Installing Python dependencies..."
        pip install -r requirements.txt
    elif [ -f "venv/Scripts/activate" ]; then
        source venv/Scripts/activate
        echo "Installing Python dependencies..."
        pip install -r requirements.txt
    fi
    
    # Create .env if it doesn't exist
    if [ ! -f ".env" ]; then
        echo "Creating .env file..."
        cp .env.example .env
        echo "⚠️  Please update backend/.env with your configuration"
    fi
    
    cd ..
else
    echo "✅ Python virtual environment already exists"
fi

echo ""
echo "📦 Setting up frontend..."
echo ""

# Setup frontend
if [ ! -d "frontend/node_modules" ]; then
    echo "Installing Node dependencies..."
    cd frontend
    npm install
    cd ..
else
    echo "✅ Node dependencies already installed"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 To start development:"
echo ""
echo "   Terminal 1 (Backend):"
echo "   cd backend"
echo "   source venv/bin/activate  # or venv\\Scripts\\activate on Windows"
echo "   python -m uvicorn app.main:app --reload"
echo ""
echo "   Terminal 2 (Frontend):"
echo "   cd frontend"
echo "   npm run dev"
echo ""
echo "📡 Then visit:"
echo "   Frontend:  http://localhost:3000"
echo "   API Docs:  http://localhost:8000/docs"
echo ""
echo "📚 For detailed information, see:"
echo "   - SETUP.md - Installation guide"
echo "   - PROJECT_OVERVIEW.md - File structure"
echo "   - GETTING_STARTED.md - Quick start"
echo ""
echo "🎉 Happy coding!"
