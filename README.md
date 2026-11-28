
# 👁️ OmniVision AI

## Real-Time Multimodal Visual Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.12-blue)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![SQLite](https://img.shields.io/badge/SQLite-Database-blue)
![YOLO](https://img.shields.io/badge/YOLO-11-purple)
![CUDA](https://img.shields.io/badge/CUDA-Supported-green)
![Version](https://img.shields.io/badge/Version-6.0-orange)

## 📌 Project Overview

OmniVision AI is an advanced full-stack multimodal artificial intelligence platform that combines computer vision, object detection, hand gesture recognition, optical character recognition, speech recognition, voice assistance and visual intelligence into a single interactive application.

The platform uses local AI models, GPU acceleration, a modern React dashboard, FastAPI REST APIs and SQLite database integration.

## 🎯 Project Objectives

- Develop a unified multimodal AI platform.
- Perform real-time object detection.
- Recognize hand gestures and count fingers.
- Extract text from images and documents.
- Enable intelligent voice interaction.
- Understand images using a vision-language model.
- Monitor hardware and AI model performance.
- Store and analyze AI-generated results.
- Provide an interactive and user-friendly dashboard.

## 🚀 Key Features

### 1. Real-Time Object Detection

- YOLO11 object detection.
- Supports 80 object classes.
- Live camera detection.
- Uploaded image detection.
- Object confidence scores.
- Bounding box visualization.
- Adjustable confidence threshold.
- CPU and CUDA support.

### 2. Document OCR

- EasyOCR text recognition.
- Extract text from uploaded images.
- Document text visualization.
- Word, character and line counting.
- Confidence score analysis.
- Text-to-speech support.

### 3. Advanced Hand Gesture Recognition

- MediaPipe hand tracking.
- Supports 21 predefined gestures.
- Real-time hand landmark visualization.
- Left and right hand identification.
- Finger counting.
- Dynamic gesture recognition.
- Gesture history and analytics.
- Voice announcements.

### 4. Intelligent Voice Assistant

- Faster-Whisper speech recognition.
- Supports 62 predefined voice commands.
- Microphone recording.
- Audio file transcription.
- Typed commands.
- Context-aware command processing.
- Text-to-speech responses.
- Adjustable speech rate and volume.

### 5. Multimodal Visual AI

- SmolVLM 500M vision-language model.
- Image understanding.
- Visual question answering.
- Scene description.
- Object identification.
- Environment understanding.
- Voice-based questions.
- CPU fallback support.
- Visual model memory management.

### 6. Interactive React Dashboard

- Modern dark-themed interface.
- Responsive dashboard.
- Sidebar navigation.
- Live camera integration.
- Interactive charts.
- Analysis history.
- System information.
- Application settings.

### 7. Database Management

- SQLite database integration.
- Optional persistent analysis history.
- Analysis timestamps.
- Processing device information.
- Processing time records.
- Individual record deletion.
- History management.

### 8. Advanced Analytics

- Total analysis count.
- Average processing time.
- Fastest and slowest analysis.
- Module-wise performance.
- Object detection frequency.
- Gesture recognition frequency.
- CPU and GPU processing distribution.
- Daily activity charts.

### 9. Hardware Monitoring

- CPU usage monitoring.
- RAM usage monitoring.
- GPU memory monitoring.
- CUDA availability.
- GPU information.
- Python and PyTorch information.
- Visual model memory release.

### 10. Report Generation

- CSV report export.
- TXT report export.
- JSON report export.
- Advanced analytics reports.

### 11. One-Click Launcher

- Automatic FastAPI startup.
- Automatic React frontend startup.
- Port conflict checking.
- Automatic browser opening.
- Windows batch file integration.

## 🛠️ Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python, JavaScript |
| Frontend | React, Vite, CSS |
| Backend | FastAPI, Uvicorn |
| Database | SQLite |
| Object Detection | YOLO11, Ultralytics |
| Computer Vision | OpenCV |
| Gesture Recognition | MediaPipe |
| OCR | EasyOCR |
| Speech Recognition | Faster-Whisper |
| Text-to-Speech | Pyttsx3 |
| Visual Intelligence | SmolVLM 500M |
| Deep Learning | PyTorch |
| Model Management | Hugging Face Transformers |
| GPU Acceleration | NVIDIA CUDA |
| Data Processing | NumPy, Pandas |
| Data Visualization | Recharts, Plotly |
| Hardware Monitoring | Psutil |
| Alternative Interface | Streamlit |
| Version Control | Git, GitHub |
| Development Environment | VS Code |

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User Input] --> B[React Dashboard]

    B --> C[FastAPI Backend]

    C --> D[YOLO11 Object Detection]
    C --> E[EasyOCR Text Recognition]
    C --> F[MediaPipe Gesture Recognition]
    C --> G[Faster-Whisper Speech Recognition]
    C --> H[SmolVLM Visual Intelligence]
    C --> I[Voice Assistant]

    I --> J[Text-to-Speech]

    D --> K[Analysis Results]
    E --> K
    F --> K
    G --> K
    H --> K
    J --> K

    K --> L[SQLite Database]
    L --> M[Advanced Analytics]
    M --> N[Report Generation]

    K --> B
    M --> B
    N --> B
```

## 📂 Project Structure

```text
OmniVision-AI/
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── AdvancedAnalytics.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   ├── package-lock.json
│   └── index.html
│
├── models/
├── app.py
├── main.py
├── ai_assistant.py
├── api_services.py
├── api_database.py
├── api_gestures.py
├── api_advanced.py
├── object_detector.py
├── camera.py
├── ocr_engine.py
├── gesture_engine.py
├── gesture_camera.py
├── voice_engine.py
├── voice_assistant.py
├── voice_dashboard.py
├── visual_engine.py
├── visual_dashboard.py
├── database.py
├── performance.py
├── advanced_analytics.py
├── setup_models.py
├── start_omnivision.bat
├── requirements.txt
├── README.md
└── .gitignore
```

Model weights, virtual environments, generated databases and build files are excluded from version control.

## 💻 System Requirements

### Recommended Software

- Python 3.12
- Node.js compatible with Vite
- npm
- Git
- Visual Studio Code
- Windows 10 or Windows 11

### Recommended Hardware

- Intel Core i5 or equivalent processor.
- 8 GB RAM or more.
- 16 GB RAM recommended for multimodal workloads.
- NVIDIA CUDA-compatible GPU recommended.
- Webcam or external camera.
- Microphone and speakers.
- Sufficient storage for AI models.

CPU-based operation is supported by several modules, although processing may be slower.

## ⚙️ Installation Guide

### Step 1: Clone the Repository

```bash
git clone https://github.com/SOFEEN-ZAID/OmniVision-AI.git
```

```bash
cd OmniVision-AI
```

### Step 2: Create a Virtual Environment

```cmd
py -3.12 -m venv venv
```

### Step 3: Activate the Virtual Environment

```cmd
venv\Scripts\activate
```

### Step 4: Upgrade Pip

```cmd
python -m pip install --upgrade pip
```

### Step 5: Install PyTorch with CUDA Support

For compatible NVIDIA GPUs:

```cmd
python -m pip install torch==2.7.1 torchvision==0.22.1 --index-url https://download.pytorch.org/whl/cu126
```

Systems without a compatible NVIDIA GPU require a suitable CPU installation of PyTorch and corresponding dependency adjustments.

### Step 6: Install Python Dependencies

```cmd
python -m pip install -r requirements.txt
```

Verify the installation:

```cmd
python -m pip check
```

The requirements file reflects the original Windows CUDA development environment. Other platforms may require dependency adjustments.

### Step 7: Install Frontend Dependencies

```cmd
cd frontend
```

```cmd
npm ci
```

```cmd
cd ..
```

## 🤖 AI Model Setup

AI model weights are excluded from GitHub because of their large file sizes.

Download the required MediaPipe hand landmarker model by running:

```cmd
python setup_models.py
```

The script automatically creates the models directory and downloads the required model if it does not already exist.

The model is stored at:

```text
models/hand_landmarker.task
```

The following models may download automatically during their first use:

- YOLO11
- EasyOCR
- Faster-Whisper
- SmolVLM 500M

An internet connection is required for initial model downloads.

After the required models have been downloaded, AI inference can run locally.

## ▶️ Run the Application

### Method 1: One-Click Launcher

Double-click:

```text
start_omnivision.bat
```

Alternatively, run:

```cmd
start_omnivision.bat
```

The launcher starts the backend and frontend and opens the dashboard in your browser.

### Method 2: Manual Startup

Open the first terminal and start the backend:

```cmd
venv\Scripts\activate
```

```cmd
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open a second terminal and start the frontend:

```cmd
cd frontend
```

```cmd
npm run dev
```

### Application URLs

| Service | URL |
|---|---|
| React Dashboard | http://localhost:5173 |
| FastAPI Backend | http://127.0.0.1:8000 |
| Swagger Documentation | http://127.0.0.1:8000/docs |
| ReDoc Documentation | http://127.0.0.1:8000/redoc |

### Method 3: Original Streamlit Dashboard

```cmd
python -m streamlit run app.py
```

Avoid running heavy AI inference simultaneously in both interfaces on systems with limited RAM or GPU memory.

## 📊 Dashboard Modules

| No. | Module |
|---|---|
| 1 | Dashboard |
| 2 | Live Camera |
| 3 | Image Detection |
| 4 | Document OCR |
| 5 | Hand Gestures |
| 6 | Voice Assistant |
| 7 | Visual AI |
| 8 | Gesture Analytics |
| 9 | Analytics |
| 10 | Advanced Analytics |
| 11 | History |
| 12 | System Information |
| 13 | Settings |

## ✋ Supported Hand Gestures

| No. | Gesture |
|---|---|
| 1 | Closed Fist |
| 2 | Open Palm / Stop |
| 3 | Thumbs Up |
| 4 | Thumbs Down |
| 5 | Peace Sign |
| 6 | OK Sign |
| 7 | Pointing Up |
| 8 | Pointing Down |
| 9 | Pointing Left |
| 10 | Pointing Right |
| 11 | I Love You |
| 12 | Rock Sign |
| 13 | Call Me |
| 14 | Pinch |
| 15 | Hand Waving |
| 16 | Clapping |
| 17 | Assalamu Alaikum |
| 18 | Heart Gesture |
| 19 | Two Open Palms |
| 20 | Three Fingers |
| 21 | Four Fingers |

## 🎙️ Example Voice Commands

- Hello
- Good morning
- What can you see?
- Count objects
- Count people
- Is there a laptop?
- Read document
- Count words
- Recognize gesture
- How many fingers?
- Count hands
- Gesture history
- GPU information
- CUDA status
- What is the time?
- Open Live Camera
- Open Image Detection
- Open Document OCR
- Speak faster
- Speak slower
- Repeat last response

## 🔗 REST API Endpoints

### Core APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/health | Backend health check |
| POST | /api/detect | Object detection |
| POST | /api/ocr | Document OCR |
| POST | /api/transcribe | Speech recognition |
| POST | /api/voice/command | Voice command processing |
| POST | /api/voice/speak | Text-to-speech |
| GET | /api/voice/commands | Supported commands |
| POST | /api/gestures/frame | Gesture recognition |
| GET | /api/gestures/supported | Supported gestures |
| POST | /api/visual/analyze | Visual intelligence |
| GET | /api/visual/status | Visual model status |
| POST | /api/visual/release | Release visual model |
| GET | /api/system | System information |
| GET | /api/history | Analysis history |
| GET | /api/analytics | Analysis statistics |

### Advanced APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/advanced/performance | Hardware monitoring |
| POST | /api/advanced/optimize | Memory cleanup |
| GET | /api/advanced/analytics | Advanced statistics |
| GET | /api/advanced/report | Analytics report |

### Report APIs

| Method | Endpoint |
|---|---|
| GET | /api/reports/csv |
| GET | /api/reports/json |
| GET | /api/reports/txt/{id} |

## 📈 Performance and Testing

### Development Environment

| Component | Configuration |
|---|---|
| Operating System | Windows |
| Python | 3.12.10 |
| GPU | NVIDIA GeForce GTX 1650 Ti |
| GPU Memory | 4 GB |
| Available System RAM | 7.78 GB total |
| Logical CPU Cores | 8 |
| PyTorch | 2.7.1+cu126 |
| CUDA Available | Yes |

### Initial Analysis Results

| AI Module | Recorded Processing Time |
|---|---|
| Object Detection | 9.34 seconds |
| Visual AI | 31.67 seconds |

These are individual recorded analyses, not comprehensive performance benchmarks. Processing times depend on model loading, hardware, image size and available memory.

### Frontend Build Results

- Production build: Successful
- Modules transformed: 2,814
- Build time: 3.75 seconds
- JavaScript bundle: 784.70 kB
- Gzip size: 231.11 kB

Future frontend optimization may include code splitting to reduce the initial bundle size.

## 🔒 Privacy and Security

- Local AI inference after model setup.
- Optional analysis history storage.
- Private databases excluded from GitHub.
- Model weights excluded from version control.
- Environment secrets excluded through .gitignore.
- Localhost-based backend operation.

The application is designed for local, single-user use. Authentication and additional security controls are required before public deployment.

## ⚠️ Limitations

- AI predictions may occasionally be inaccurate.
- Visual AI responses may contain incorrect information.
- Gesture recognition depends on lighting and camera quality.
- Dynamic gesture recognition depends on frame sampling.
- Voice commands use predefined command handling.
- Initial model loading may take additional time.
- Heavy AI workloads require sufficient RAM and GPU memory.
- Memory cleanup does not guarantee faster inference.
- The application is not designed for safety-critical decisions.

## 🔮 Future Scope

- WebSocket-based real-time video streaming.
- Improved multilingual voice assistance.
- Custom object detection models.
- Improved dynamic gesture recognition.
- Sign language translation.
- Advanced vision-language models.
- Mobile application integration.
- Docker containerization.
- Cloud deployment.
- User authentication.
- Automated regression testing.
- Frontend code splitting.
- Comprehensive model performance benchmarking.

## 📅 Development Roadmap

| Day | Development Stage |
|---|---|
| Day 1 | YOLO11 Object Detection |
| Day 2 | OCR and Hand Gesture Recognition |
| Day 3 | Intelligent Voice Assistant |
| Day 4 | Multimodal Visual Intelligence |
| Day 5 | React, FastAPI and SQLite Integration |
| Day 6 | Advanced Analytics, Optimization and Documentation |

## 👨‍💻 Developer

**Sofeen Zaid**

Artificial Intelligence and Machine Learning Student

GitHub: https://github.com/SOFEEN-ZAID

## 🙏 Acknowledgements

- Ultralytics
- Google MediaPipe
- OpenCV
- PyTorch
- Hugging Face
- EasyOCR
- Faster-Whisper
- FastAPI
- React
- Streamlit
- NVIDIA CUDA

## ⭐ Project Status

OmniVision AI Version 6.0

Developed as an academic and AIML portfolio project demonstrating the integration of computer vision, speech recognition, multimodal artificial intelligence and full-stack development.

---

If you find this project useful, consider giving the repository a star.
