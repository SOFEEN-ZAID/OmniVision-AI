
@echo off
setlocal
title OmniVision AI - Version 8.0
cd /d "%~dp0"

echo ==========================================
echo       OMNIVISION AI VERSION 8.0
echo       LOCAL AUTHENTICATED MODE
echo ==========================================

if not exist "venv\Scripts\python.exe" goto failed
if not exist "frontend\dist\index.html" goto failed

netstat -ano | findstr ":8000 " | findstr "LISTENING" >nul
if not errorlevel 1 (
    echo Stop the existing backend first.
    pause
    exit /b 1
)

set "OMNIVISION_DEMO=1"
set "OMNIVISION_LOCAL_SESSION=1"
set "OMNIVISION_USERNAME=guest"

for /f %%i in ('venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(24))"') do set "OMNIVISION_PASSWORD=%%i"

if not defined OMNIVISION_PASSWORD goto failed

echo.
echo Username: %OMNIVISION_USERNAME%
echo Password: %OMNIVISION_PASSWORD%
echo.
echo Keep your password private.
echo Local address:
echo http://127.0.0.1:8000/index.html
echo.
echo Press Ctrl+C to stop the application.
echo.

venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000

pause
exit /b

:failed
echo Application startup failed.
echo Check your virtual environment and frontend build.
pause
exit /b 1
