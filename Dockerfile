
# Stage 1: Build React frontend
FROM node:24-bookworm-slim AS frontend-builder

WORKDIR /build

COPY frontend/package*.json ./

RUN npm ci

COPY frontend/ ./

RUN npm run build


# Stage 2: Python backend
FROM python:3.12-slim-bookworm

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV OMNIVISION_BROWSER_SPEECH=1

RUN apt-get update && apt-get install -y \
    libgl1 \
    libegl1 \
    libgles2 \
    libglib2.0-0 \
    libgomp1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY requirements_cloud.txt .

RUN pip install --no-cache-dir --upgrade pip

RUN pip install --no-cache-dir \
    torch==2.7.1 torchvision==0.22.1 \
    --index-url https://download.pytorch.org/whl/cpu

RUN pip install --no-cache-dir \
    -r requirements_cloud.txt

COPY *.py ./

COPY --from=frontend-builder \
    /build/dist ./frontend/dist

RUN mkdir -p models

RUN python -m compileall -q /app

CMD ["python", "--version"]

