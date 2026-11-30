
# 👁️ OmniVision AI

## Real-Time Multimodal Visual Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.12-blue)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![SQLite](https://img.shields.io/badge/SQLite-Database-blue)
![YOLO](https://img.shields.io/badge/YOLO-11-purple)
![CUDA](https://img.shields.io/badge/CUDA-Supported-green)
![Tailscale](https://img.shields.io/badge/Deployment-Private_HTTPS-blue)
![Version](https://img.shields.io/badge/Version-7.0-orange)

## 📌 Project Overview

OmniVision AI is a full-stack multimodal artificial intelligence platform combining computer vision, object detection, hand gesture recognition, optical character recognition, speech recognition, voice assistance and visual intelligence.

The platform integrates local AI models, GPU acceleration, a modern React dashboard, FastAPI REST APIs and SQLite database management.

Version 7.0 introduces private HTTPS deployment, mobile browser compatibility, password-protected guest access and one-click hosting using Tailscale.

## 🌟 Project Highlights

| Feature | Capability |
|---|---|
| Object Detection | 80 object classes |
| Gesture Recognition | 21 predefined gestures |
| Voice Assistant | 62 predefined commands |
| Dashboard | 13 personal-mode modules |
| Visual Intelligence | SmolVLM 500M |
| GPU Acceleration | NVIDIA CUDA |
| Database | SQLite |
| Deployment | Private HTTPS |
| Device Testing | Windows laptop and iPhone |
| Application Modes | Personal and Guest |

## 🎯 Project Objectives

- Develop a unified multimodal AI platform.
- Perform real-time object detection.
- Recognize static and dynamic hand gestures.
- Extract text from images and documents.
- Enable intelligent voice interaction.
- Understand images using a vision-language model.
- Monitor hardware and AI performance.
- Store and analyze AI-generated results.
- Provide private access across authorized devices.
- Demonstrate full-stack AI application development.

## 🚀 Key Features

### 1. Real-Time Object Detection

- YOLO11 object detection.
- Supports 80 object classes.
- Live camera and uploaded image detection.
- Bounding box visualization.
- Object confidence scores.
- Adjustable confidence threshold.
- CPU and CUDA support.

### 2. Document OCR

- EasyOCR text recognition.
- Text extraction from images.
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
- Gesture history and analytics in personal mode.
- Automatic voice announcements.
- Separate temporary guest gesture sessions.

### 4. Intelligent Voice Assistant

- Faster-Whisper speech recognition.
- 62 predefined voice commands.
- Microphone recording.
- Audio file transcription.
- Typed commands.
- Context-aware command processing.
- Browser-based speech synthesis.
- Adjustable speech rate and volume.

### 5. Multimodal Visual AI

- SmolVLM 500M vision-language model.
- Image understanding.
- Visual question answering.
- Scene description.
- Object identification.
- Environment understanding.
- Voice-based questions.
- CPU fallback.
- Visual model memory management.

### 6. Interactive React Dashboard

- Modern dark-themed interface.
- Responsive dashboard.
- Sidebar navigation.
- Live camera integration.
- Interactive charts.
- Analysis history.
- Application settings.
- Dedicated guest-mode interface.

### 7. Database Management

- SQLite database integration.
- Optional persistent analysis history.
- Analysis timestamps.
- Processing device information.
- Processing time records.
- Individual record deletion.
- Separate personal and demo database paths.
- Disabled persistent analysis saving in guest mode.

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
- Available in personal mode.

### 11. Private HTTPS Deployment

- Tailscale Serve integration.
- Private access within an authorized network.
- HTTPS browser access.
- Password-protected guest mode.
- Windows and iPhone browser compatibility.
- Local AI inference on the host laptop.
- No public router port forwarding required.

### 12. Guest Access Controls

- HTTP Basic authentication over HTTPS.
- Randomly generated guest password.
- API endpoint allowlist.
- Restricted personal reports and history.
- Upload size validation.
- Request rate limiting.
- Concurrent AI request protection.
- Temporary gesture session separation.
- Browser-side voice announcements.
- Disabled persistent guest analysis saving.

### 13. One-Click Launchers

- Personal application launcher.
- Private guest hosting launcher.
- Hosting shutdown launcher.
- Automatic backend startup.
- Port conflict checking.
- Backend authentication checks.
- Random password generation.

## 🛠️ Technology Stack

| Category | Technology |
|---|---|
| Programming Languages | Python, JavaScript |
| Frontend | React, Vite, CSS |
| Backend | FastAPI, Uvicorn |
| Database | SQLite |
| Object Detection | YOLO11, Ultralytics |
| Computer Vision | OpenCV |
| Gesture Recognition | MediaPipe |
| OCR | EasyOCR |
| Speech Recognition | Faster-Whisper |
| Text-to-Speech | Web Speech API, Pyttsx3 |
| Visual Intelligence | SmolVLM 500M |
| Deep Learning | PyTorch |
| Model Management | Hugging Face Transformers |
| GPU Acceleration | NVIDIA CUDA |
| Data Processing | NumPy, Pandas |
| Visualization | Recharts, Plotly |
| Hardware Monitoring | Psutil |
| Alternative Interface | Streamlit |
| Private Networking | Tailscale |
| Deployment | Tailscale Serve, HTTPS |
| Authentication | HTTP Basic Authentication |
| Version Control | Git, GitHub |
| Development Environment | VS Code |

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Personal User] --> B[React Dashboard]
    X[Authorized Guest Device] --> Y[Tailscale Private HTTPS]
    Y --> Z[Guest Authentication and Access Controls]
    Z --> B
    B --> C[FastAPI Backend]

    C --> D[YOLO11 Object Detection]
    C --> E[EasyOCR Text Recognition]
    C --> F[MediaPipe Gesture Recognition]
    C --> G[Faster-Whisper Speech Recognition]
    C --> H[SmolVLM Visual Intelligence]
    C --> I[Voice Assistant]

    D --> K[Analysis Results]
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K

    K --> B
    K --> P{Personal Mode?}
    P -->|Optional Saving| L[SQLite Database]
    P -->|Guest Mode| Q[No Persistent Analysis Saving]

    L --> M[Advanced Analytics]
    M --> N[Report Generation]
    M --> B
    N --> B
    B --> J[Browser Speech Synthesis]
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
│   ├── vite.config.js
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
├── deployment_security.py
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
├── start_private_hosting.bat
├── stop_private_hosting.bat
├── requirements.txt
├── README.md
└── .gitignore
```

Model weights, virtual environments, generated databases and frontend build files are excluded from version control.

## 💻 System Requirements

### Recommended Software

- Python 3.12
- Node.js compatible with Vite
- npm
- Git
- Visual Studio Code
- Windows 10 or Windows 11
- Tailscale for private hosting

### Recommended Hardware

- Intel Core i5 or equivalent processor.
- Minimum 8 GB RAM recommended.
- 16 GB RAM preferred for multimodal workloads.
- NVIDIA CUDA-compatible GPU recommended.
- Webcam or external camera.
- Microphone and speakers.
- Sufficient storage for AI models.

Several modules support CPU-based operation, although processing may be slower.

## ⚙️ Installation Guide

### Step 1: Clone the Repository

```cmd
git clone https://github.com/SOFEEN-ZAID/OmniVision-AI.git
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

CPU-only systems require a suitable CPU installation of PyTorch and corresponding dependency adjustments.

### Step 6: Install Python Dependencies

```cmd
python -m pip install -r requirements.txt
python -m pip check
```

The requirements file reflects the original Windows CUDA development environment. Other platforms may require dependency adjustments.

### Step 7: Install Frontend Dependencies

```cmd
cd frontend
npm ci
npm run build
cd ..
```

### Step 8: Download Required Models

```cmd
python setup_models.py
```

The script downloads the required MediaPipe hand landmarker model if it does not already exist.

Model location:

```text
models/hand_landmarker.task
```

The following models may download automatically during their first use:

- YOLO11
- EasyOCR
- Faster-Whisper
- SmolVLM 500M

An internet connection is required for initial model downloads. AI inference can run locally after model setup.

## ▶️ Running the Application

### Method 1: Personal Mode

Ensure private hosting is disabled and the guest backend is stopped.

Double-click:

```text
start_omnivision.bat
```

The launcher starts the backend and frontend and opens the dashboard.

### Method 2: Manual Startup

Start the backend:

```cmd
venv\Scripts\activate
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open a second terminal:

```cmd
cd frontend
npm run dev
```

### Local Application URLs

| Service | URL |
|---|---|
| React Dashboard | http://localhost:5173 |
| FastAPI Backend | http://127.0.0.1:8000 |
| Production Dashboard | http://127.0.0.1:8000/index.html |
| Swagger Documentation | http://127.0.0.1:8000/docs |
| ReDoc Documentation | http://127.0.0.1:8000/redoc |

### Method 3: Original Streamlit Dashboard

```cmd
python -m streamlit run app.py
```

Avoid running heavy AI inference simultaneously in multiple interfaces on systems with limited RAM or GPU memory.

## 🌐 Private Hosting

OmniVision AI supports private laptop-based hosting through Tailscale Serve.

The AI models execute on the host laptop, while authorized devices access the application through their browsers.

### Hosting Requirements

- Tailscale installed and connected.
- Authorized private network access.
- HTTPS enabled for Tailscale Serve.
- Production frontend built successfully.
- Host laptop switched on and awake.
- Sufficient available system memory.

### Start Private Hosting

Stop any existing personal-mode backend before launching guest mode.

Double-click:

```text
start_private_hosting.bat
```

The launcher:

1. Checks required files and dependencies.
2. Resets existing Serve configuration.
3. Checks backend port availability.
4. Enables guest mode.
5. Generates a random guest password.
6. Starts the FastAPI backend.
7. Verifies authentication.
8. Starts private HTTPS hosting.

If the backend needs additional startup time, select Retry.

Use the HTTPS address displayed by Tailscale and append:

```text
/index.html
```

Sign in using the generated guest credentials.

Keep the password and private hosting address confidential.

### Mobile Access

Authorized mobile devices can access the application using a compatible browser while connected to the private Tailscale network.

Camera and microphone permissions may be required.

The application has been functionally tested on an iPhone using Safari.

### Stop Private Hosting

Run:

```text
stop_private_hosting.bat
```

Verify that hosting has stopped:

```cmd
tailscale serve status
```

Expected result:

```text
No serve config
```

Close the guest backend window before starting personal mode.

Never expose the personal-mode backend through Tailscale Serve or a public tunnel.

## 🔐 Personal Mode vs Guest Mode

| Feature | Personal | Guest |
|---|---|---|
| Dashboard | Yes | Yes |
| Live Camera | Yes | Yes |
| Image Detection | Yes | Yes |
| Document OCR | Yes | Yes |
| Hand Gestures | Yes | Yes |
| Voice Assistant | Yes | Yes |
| Visual AI | Yes | Yes |
| Settings | Yes | Yes |
| Persistent History | Optional | Disabled |
| Gesture Analytics | Yes | Restricted |
| Advanced Analytics | Yes | Restricted |
| Report Downloads | Yes | Restricted |
| System Information Page | Yes | Hidden |
| Password Authentication | No | Yes |
| Private HTTPS Hosting | Not intended | Yes |

Guest mode may still expose limited system metadata required by the dashboard.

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

Some commands are restricted or have limited functionality in guest mode.

## 🔗 REST API Endpoints

### Core APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/health | Backend health check |
| POST | /api/detect | Object detection |
| POST | /api/ocr | Document OCR |
| POST | /api/transcribe | Speech recognition |
| POST | /api/voice/command | Voice command processing |
| POST | /api/voice/speak | Server text-to-speech |
| GET | /api/voice/commands | Supported commands |
| POST | /api/gestures/frame | Gesture recognition |
| POST | /api/gestures/reset | Reset gesture session |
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

Guest mode restricts API access using an endpoint allowlist. Advanced analytics and report endpoints are not available to guests.

## 📈 Performance and Testing

### Development Environment

| Component | Configuration |
|---|---|
| Operating System | Windows |
| Python | 3.12.10 |
| GPU | NVIDIA GeForce GTX 1650 Ti |
| GPU Memory | 4 GB |
| System RAM | 7.78 GB total |
| Logical CPU Cores | 8 |
| PyTorch | 2.7.1+cu126 |
| CUDA Available | Yes |

### Initial Analysis Results

| AI Module | Recorded Processing Time |
|---|---|
| Object Detection | 9.34 seconds |
| Visual AI | 31.67 seconds |

These are individual recorded analyses, not comprehensive performance benchmarks.

Processing times depend on model loading, hardware, image size and available memory.

### Latest Recorded Frontend Build

| Metric | Result |
|---|---|
| Production Build | Successful |
| Modules Transformed | 2,814 |
| Build Time | 3.03 seconds |
| JavaScript Bundle | 785.72 kB |
| Gzip Size | 231.53 kB |

Future frontend optimization may include code splitting.

### Guest Mode Testing

| Test | Observed Result |
|---|---|
| Unauthenticated API request | HTTP 401 |
| Authenticated health request | HTTP 200 |
| Restricted report request | HTTP 403 |
| Empty image upload | HTTP 400 |
| Invalid image upload | HTTP 400 |
| Oversized upload | HTTP 413 |
| Concurrent AI requests | HTTP 200 / 429 / 429 |
| Separate gesture processors | Passed |
| Separate gesture histories | Passed |
| Individual session reset | Passed |

Session separation was verified through direct processor tests. These results do not constitute a comprehensive security audit.

### Cross-Device Functional Testing

| Feature | Laptop | iPhone |
|---|---|---|
| Private HTTPS Dashboard | Passed | Passed |
| Live Camera | Passed | Passed |
| Image Detection | Passed | Passed |
| Document OCR | Passed | Passed |
| Hand Gestures | Passed | Passed |
| Voice Announcements | Passed | Passed |
| Voice Assistant | Passed | Passed |
| Visual AI | Passed | Passed |

Results are based on manual developer testing.

## 🔒 Privacy and Security

Version 7.0 introduces additional controls for private demonstrations:

- Local AI inference after model setup.
- Private HTTPS networking.
- Password-protected guest access.
- Random password generation.
- Restricted guest API endpoints.
- Separate personal and demo database paths.
- Disabled persistent guest analysis saving.
- Temporary gesture session separation.
- Image and audio upload limits.
- Request rate limiting.
- Concurrent AI request protection.
- No-cache response headers.
- Private databases excluded from GitHub.
- Environment secrets excluded from version control.
- Localhost-based backend operation.

### Security Limitations

- Guest authentication uses shared credentials rather than individual accounts.
- Gesture session identifiers are not individual authentication credentials.
- Temporary session information may remain in memory until cleanup.
- Upload protections are not a complete streaming-body security solution.
- Browser speech services may depend on the device or external services.
- The application has not undergone an independent security audit.
- Private hosting is intended for trusted, authorized users only.
- Public internet deployment is not supported by the current security design.

## ⚠️ General Limitations

- AI predictions may occasionally be inaccurate.
- Visual AI responses may contain incorrect information.
- Gesture recognition depends on lighting and camera quality.
- Dynamic gesture recognition depends on frame sampling.
- Voice commands use predefined command handling.
- Initial model loading may take additional time.
- Heavy AI workloads require sufficient RAM and GPU memory.
- Memory cleanup does not guarantee faster inference.
- Network latency affects remote camera processing.
- The host laptop must remain awake during hosting.
- One active AI user is recommended on the tested hardware.
- The application is not intended for safety-critical decisions.

## 🔮 Future Scope

- WebSocket-based real-time video streaming.
- Improved multilingual voice assistance.
- Custom object detection models.
- Improved dynamic gesture recognition.
- Sign language translation.
- Advanced vision-language models.
- Dedicated mobile application.
- Docker containerization.
- Individual user authentication.
- Role-based access control.
- Improved session management.
- Automated regression testing.
- Independent security testing.
- Frontend code splitting.
- Comprehensive performance benchmarking.
- Production cloud deployment after security improvements.

## 📅 Development Roadmap

| Day | Development Stage | Status |
|---|---|---|
| Day 1 | YOLO11 Object Detection | Completed |
| Day 2 | OCR and Hand Gesture Recognition | Completed |
| Day 3 | Intelligent Voice Assistant | Completed |
| Day 4 | Multimodal Visual Intelligence | Completed |
| Day 5 | React, FastAPI and SQLite | Completed |
| Day 6 | Advanced Analytics and Optimization | Completed |
| Day 7 | Private Hosting and Mobile Testing | Functionally Tested |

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
- Tailscale

## ⭐ Project Status

**OmniVision AI — Version 7.0**

Developed as an academic and AIML portfolio project demonstrating:

- Artificial Intelligence
- Machine Learning
- Deep Learning
- Computer Vision
- Multimodal AI
- Speech Recognition
- Full-Stack Development
- REST API Development
- Database Management
- GPU Acceleration
- Private Application Deployment
- Cross-Device Compatibility

The application has passed manual functional testing on a Windows laptop and iPhone.

---

If you find this project useful, consider giving the repository a star.


## Live Web Demo

Try OmniVision AI directly in your browser:

https://sofeen-zaid.github.io/OmniVision-AI-Web/

### Web Edition Features

- Real-time object detection
- Hand tracking and gesture recognition
- OCR text recognition
- Voice commands
- Automatic voice speaking
- Activity history
- Mobile responsive interface

The Web Edition runs directly in the browser
without Docker, Python or Tailscale.

### Version 9 Development

- Docker CPU compatibility
- Local authentication system
- Offline AI model support
- One-click application launcher
- FastAPI backend

The full Python version is designed for local use.
Production cloud deployment remains future work.
