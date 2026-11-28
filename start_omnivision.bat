
@echo off
title OmniVision AI Launcher
color 0B

cd /d "%~dp0"

echo ========================================
echo       OMNIVISION AI VERSION 6.0
echo ========================================
echo.

if not exist "venv\Scripts\python.exe" (
    echo ERROR: Python virtual environment not found.
    pause
    exit /b 1
)

if not exist "frontend\node_modules" (
    echo ERROR: Frontend dependencies not installed.
    pause
    exit /b 1
)

where npm >nul 2>&1

if errorlevel 1 (
    echo ERROR: Node.js or npm not found.
    pause
    exit /b 1
)

netstat -ano | findstr ":8000 " | findstr "LISTENING" >nul

if not errorlevel 1 (
    echo ERROR: Port 8000 is already in use.
    echo Stop your existing backend first.
    pause
    exit /b 1
)

netstat -ano | findstr ":5173 " | findstr "LISTENING" >nul

if not errorlevel 1 (
    echo ERROR: Port 5173 is already in use.
    echo Stop your existing frontend first.
    pause
    exit /b 1
)

echo Starting FastAPI backend...

start "OmniVision Backend" /D "%~dp0" cmd /k "venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000"

echo Starting React frontend...

start "OmniVision Frontend" /D "%~dp0frontend" cmd /k "npm run dev -- --host localhost --port 5173 --strictPort"

timeout /t 5 /nobreak >nul

start "" "http://localhost:5173/"

echo.
echo OmniVision AI launch commands completed.
echo Check both server windows for errors.
echo.
echo To stop the application:
echo Press CTRL+C in both server windows.
echo.

pause
