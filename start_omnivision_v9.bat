
@echo off
title OmniVision AI v9
cd /d "%~dp0"

docker info >nul 2>&1
if errorlevel 1 (
    echo Please start Docker Desktop first.
    pause
    exit /b 1
)

echo Starting OmniVision AI v9...

docker run --rm --name omnivision-v9-final ^
 --network host ^
 -e HF_HUB_OFFLINE=1 ^
 -e TRANSFORMERS_OFFLINE=1 ^
 -e OMP_NUM_THREADS=2 ^
 -e MKL_NUM_THREADS=2 ^
 -v "%cd%\models:/app/models:ro" ^
 -v "%cd%\yolo11n.pt:/app/yolo11n.pt:ro" ^
 omnivision-ai:v9-cpu ^
 python -m uvicorn main:app --host 127.0.0.1 --port 8000 --workers 1

pause
