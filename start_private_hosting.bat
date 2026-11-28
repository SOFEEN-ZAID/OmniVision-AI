
@echo off
setlocal
title OmniVision AI - Private Hosting
cd /d "%~dp0"

echo ==========================================
echo     OMNIVISION AI - PRIVATE HOSTING
echo ==========================================

if not exist "venv\Scripts\python.exe" goto failed
if not exist "frontend\dist\index.html" goto failed

where tailscale >nul 2>&1
if errorlevel 1 goto failed

tailscale serve reset
if errorlevel 1 goto failed

netstat -ano | findstr ":8000 " | findstr "LISTENING" >nul
if not errorlevel 1 (
    echo Stop the existing backend first.
    pause
    exit /b 1
)

set "OMNIVISION_DEMO=1"
set "OMNIVISION_USERNAME=guest"

for /f %%i in ('venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(24))"') do set "OMNIVISION_PASSWORD=%%i"

if not defined OMNIVISION_PASSWORD goto failed

start "OmniVision Guest Backend" "venv\Scripts\python.exe" -m uvicorn main:app --host 127.0.0.1 --port 8000

echo Waiting for backend...

:wait_backend
timeout /t 3 /nobreak >nul
venv\Scripts\python.exe -c "import requests,os; r=requests.get('http://127.0.0.1:8000/api/health',auth=('guest',os.environ['OMNIVISION_PASSWORD']),timeout=3); assert r.status_code==200; assert requests.get('http://127.0.0.1:8000/api/health',timeout=3).status_code==401" >nul 2>&1
if errorlevel 1 (
    echo Backend not ready. Check backend window.
    choice /c RC /m "Retry or Cancel"
    if errorlevel 2 goto failed
    goto wait_backend
)

echo.
echo Username: %OMNIVISION_USERNAME%
echo Password: %OMNIVISION_PASSWORD%
echo.
echo Keep these credentials private.
echo Add /index.html to the HTTPS address.
echo Press Ctrl+C to stop private hosting.
echo.

tailscale serve 8000

tailscale serve reset
pause
exit /b

:failed
echo Hosting setup failed or cancelled.
echo Check the requirements and backend window.
pause
exit /b 1
