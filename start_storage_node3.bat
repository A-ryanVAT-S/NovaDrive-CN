@echo off
echo ========================================
echo Starting NovaDrive Storage Node 3
echo ========================================

cd /d "%~dp0storage_node"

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
echo Starting storage node 3 on port 8003...
echo Press Ctrl+C to stop the server
echo.
python main.py --node-id node3 --port 8003

pause
