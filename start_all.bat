@echo off
echo ========================================
echo Starting NovaDrive System
echo ========================================
echo.
echo This will start:
echo - Coordinator (port 8000)
echo - Storage Node 1 (port 8001)
echo - Storage Node 2 (port 8002)
echo - Storage Node 3 (port 8003)
echo.
echo Each component will run in a separate window
echo Close individual windows to stop specific components
echo.
pause

echo Starting Coordinator...
start "NovaDrive Coordinator" cmd /k "%~dp0start_coordinator.bat"

timeout /t 3 /nobreak >nul

echo Starting Storage Node 1...
start "NovaDrive Storage Node 1" cmd /k "%~dp0start_storage_node1.bat"

timeout /t 2 /nobreak >nul

echo Starting Storage Node 2...
start "NovaDrive Storage Node 2" cmd /k "%~dp0start_storage_node2.bat"

timeout /t 2 /nobreak >nul

echo Starting Storage Node 3...
start "NovaDrive Storage Node 3" cmd /k "%~dp0start_storage_node3.bat"

echo.
echo ========================================
echo All components started!
echo ========================================
echo.
echo Coordinator: http://localhost:8000
echo Storage Node 1: http://localhost:8001
echo Storage Node 2: http://localhost:8002
echo Storage Node 3: http://localhost:8003
echo.
echo Close the individual windows to stop services
echo.
pause
