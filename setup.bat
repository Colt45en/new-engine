@echo off
REM Quick start script for World Engine IDE (Windows)

echo.
echo 🚀 World Engine IDE - Quick Start Script (Windows)
echo =====================================================
echo.

REM Check if we're in the right directory
if not exist "SETUP.md" (
    echo ❌ Error: Please run this script from the project root directory
    echo    Current: %cd%
    echo    Expected: c:\Users\colte\new-engine
    pause
    exit /b 1
)

echo ✅ Found project root
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.9+
    pause
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✅ Python %PYTHON_VERSION% found

REM Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js not found. Please install Node.js 14+
    pause
    exit /b 1
)
for /f %%i in ('node --version') do set NODE_VERSION=%%i
echo ✅ Node.js %NODE_VERSION% found

REM Check npm
npm --version >nul 2>&1
if errorlevel 1 (
    echo ❌ npm not found. Please install npm
    pause
    exit /b 1
)
for /f %%i in ('npm --version') do set NPM_VERSION=%%i
echo ✅ npm %NPM_VERSION% found

echo.
echo 📦 Setting up backend...
echo.

REM Setup backend
if not exist "backend\venv" (
    echo Creating Python virtual environment...
    cd backend
    python -m venv venv
    
    echo Installing Python dependencies...
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
    
    REM Create .env if it doesn't exist
    if not exist ".env" (
        echo Creating .env file...
        copy .env.example .env
        echo ⚠️  Please update backend\.env with your configuration
    )
    
    cd ..
) else (
    echo ✅ Python virtual environment already exists
)

echo.
echo 📦 Setting up frontend...
echo.

REM Setup frontend
if not exist "frontend\node_modules" (
    echo Installing Node dependencies...
    cd frontend
    call npm install
    cd ..
) else (
    echo ✅ Node dependencies already installed
)

echo.
echo ✅ Setup complete!
echo.
echo 🚀 To start development:
echo.
echo    Terminal 1 (Backend^):
echo    cd backend
echo    venv\Scripts\activate.bat
echo    python -m uvicorn app.main:app --reload
echo.
echo    Terminal 2 (Frontend^):
echo    cd frontend
echo    npm run dev
echo.
echo 📡 Then visit:
echo    Frontend:  http://localhost:3000
echo    API Docs:  http://localhost:8000/docs
echo.
echo 📚 For detailed information, see:
echo    - SETUP.md - Installation guide
echo    - PROJECT_OVERVIEW.md - File structure
echo    - GETTING_STARTED.md - Quick start
echo.
echo 🎉 Happy coding!
echo.
pause
