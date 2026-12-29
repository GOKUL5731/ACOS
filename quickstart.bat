@echo off
title ACOS - Artificial Cognitive Operating System
color 0A

echo.
echo ============================================
echo    ACOS - Artificial Cognitive OS
echo    One-Click Startup Script
echo ============================================
echo.

REM Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found.
    echo Please download and install Python from: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Check for Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js not found.
    echo Please download and install Node.js from: https://nodejs.org/
    pause
    exit /b 1
)

echo [✓] Prerequisites check passed
echo.

REM Store current directory
set "ROOT_DIR=%CD%"

REM Setup Backend
echo [1/4] Setting up Backend...
cd "%ROOT_DIR%\backend"

if not exist "venv" (
    echo     Creating virtual environment...
    python -m venv venv
)

if not exist "venv\Scripts\activate.bat" (
    echo     [ERROR] Virtual environment creation failed
    pause
    exit /b 1
)

echo     Installing dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt --quiet

if %errorlevel% neq 0 (
    echo     [ERROR] Failed to install Python dependencies
    pause
    exit /b 1
)

echo     Starting backend server...
echo     NOTE: First run will download AI models (this may take several minutes)
start "ACOS Backend" cmd /k "title ACOS Backend && cd /d %CD% && call venv\Scripts\activate.bat && python main.py"

cd "%ROOT_DIR%"

REM Wait for backend
echo     Waiting for backend to initialize...
timeout /t 10 /nobreak >nul

REM Setup Frontend
echo [2/4] Setting up Frontend...
cd "%ROOT_DIR%\frontend"

if not exist "node_modules" (
    echo     Installing Node.js dependencies...
    call npm install --silent
)

if %errorlevel% neq 0 (
    echo     [ERROR] Failed to install Node.js dependencies
    pause
    exit /b 1
)

echo     Starting frontend server...
start "ACOS Frontend" cmd /k "title ACOS Frontend && cd /d %CD% && npm start"

cd "%ROOT_DIR%"

REM Create data directory if it doesn't exist
echo [3/4] Setting up data directories...
if not exist "data" mkdir data
if not exist "backend\data" mkdir backend\data

echo [4/4] Final checks...
timeout /t 2 /nobreak >nul

echo.
echo ============================================
echo    ACOS IS NOW RUNNING!
echo ============================================
echo.
echo    🌐 Frontend: http://localhost:3000
echo    🔧 Backend:  http://localhost:8001
echo    📚 API Docs: http://localhost:8001/docs
echo.
echo    Press any key to open ACOS in your browser...
pause >nul

start http://localhost:3000

echo.
echo ============================================
echo    Servers are running in separate windows
echo    Close those windows to stop ACOS
echo ============================================
echo.
echo    Press any key to close this launcher...
pause >nul
