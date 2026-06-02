@echo off
REM AURIX Brain Server - Development Startup Script for Windows

echo ======================================
echo   AURIX Brain Server - Development
echo ======================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Check if venv exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate venv
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Install/update requirements
echo Installing dependencies...
pip install -r requirements.txt
echo.

REM Check if .env exists
if not exist .env (
    echo Creating .env file from template...
    copy .env.example .env
    echo NOTE: Please edit .env file with your configuration
    echo.
)

REM Initialize database
echo Initializing database...
python -c "from brain_server import app, init_db; init_db()"
echo.

REM Start server
echo ======================================
echo Starting AURIX Brain Server...
echo Server: http://localhost:5000
echo Dashboard: http://localhost:5000/Aurix%20Dashboard.htm
echo Health Check: http://localhost:5000/api/health
echo ======================================
echo.

python brain_server.py

pause
