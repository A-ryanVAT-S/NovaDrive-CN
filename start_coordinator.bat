@echo off
echo ========================================
echo Starting NovaDrive Coordinator
echo ========================================

cd /d "%~dp0coordinator"

echo.
echo Checking Python environment...
python --version
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

echo.
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Starting coordinator on port 8000...
echo Press Ctrl+C to stop the server
echo.
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

pause
