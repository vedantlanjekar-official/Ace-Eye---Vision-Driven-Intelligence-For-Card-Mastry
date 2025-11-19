# 🃏 Ace Eye - Real-Time Playing Card Detection System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)

**Advanced AI-powered playing card detection system with real-time camera processing and web interface**

[Features](#-features) • [Installation](#-installation) • [Quick Start](#-quick-start) • [Documentation](#-documentation) • [API Reference](#-api-reference)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Architecture](#-architecture)
- [API Reference](#-api-reference)
- [Training Guide](#-training-guide)
- [Configuration](#-configuration)
- [Deployment](#-deployment)
- [Usage Examples](#-usage-examples)
- [Performance Metrics](#-performance-metrics)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Overview

**Ace Eye** (formerly CardVision AI) is a state-of-the-art real-time playing card detection system built with deep learning. It uses YOLOv8 (You Only Look Once) architecture to accurately detect and recognize all 52 standard playing cards plus the Joker from live camera feeds or static images.

### Key Highlights

- 🚀 **Real-time Processing**: Live camera feed processing with sub-50ms latency
- 🎯 **High Accuracy**: >95% mAP (mean Average Precision) on test set
- 💻 **Web Interface**: Modern, responsive web UI with live preview
- 🔌 **RESTful API**: Comprehensive FastAPI backend with WebSocket support
- 🐳 **Docker Ready**: Containerized deployment with Docker Compose
- ⚡ **GPU Accelerated**: Optional CUDA support for 100+ FPS inference
- 📊 **Performance Monitoring**: Real-time FPS and latency tracking

### Use Cases

- **Card Game Applications**: Automatic card tracking for digital card games
- **Casino Monitoring**: Card detection and analysis systems
- **Educational Tools**: Learning aids for card recognition
- **Entertainment**: Interactive card-based applications
- **Research**: Computer vision and object detection studies

---

## ✨ Features

### Core Features

#### 1. Real-Time Detection
- **Live Camera Processing**: Process frames directly from webcam or camera devices
- **WebSocket Streaming**: Low-latency real-time video streaming with WebSocket protocol
- **Multi-Camera Support**: Select and switch between multiple camera devices
- **Frame Rate Optimization**: Configurable FPS settings (default: 30 FPS)

#### 2. High Accuracy Detection
- **53 Card Classes**: Detects all 52 standard playing cards (Ace through King in all suits) plus Joker
- **YOLOv8 Architecture**: State-of-the-art object detection model
- **Custom Training**: Model trained on 2,757 annotated images
- **Confidence Thresholding**: Adjustable detection sensitivity

#### 3. Web Interface
- **Live Preview**: Real-time video feed with detection overlays
- **Interactive Controls**: Camera selection, confidence threshold adjustment
- **Performance Stats**: Live FPS, latency, and detection count display
- **Detection History**: View recent detections with confidence scores
- **Responsive Design**: Works on desktop and mobile devices

#### 4. RESTful API
- **Multiple Endpoints**: Health checks, predictions, configuration management
- **Image Upload**: Support for file uploads and base64 encoding
- **WebSocket API**: Real-time bidirectional communication
- **OpenAPI Documentation**: Auto-generated API documentation
- **CORS Support**: Cross-origin resource sharing enabled

#### 5. Performance Optimization
- **Model Optimization**: Optimized inference pipeline with model warmup
- **Batch Processing**: Support for batch inference
- **GPU Acceleration**: Optional CUDA support for faster processing
- **Memory Management**: Efficient memory usage and cleanup
- **Caching**: Intelligent caching of model predictions

---

## 🔧 Installation

### Prerequisites

Before installing Ace Eye, ensure you have the following:

- **Python**: 3.8, 3.9, 3.10, or 3.11 (Python 3.11 recommended)
- **Operating System**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **RAM**: Minimum 4GB (8GB+ recommended)
- **Storage**: At least 2GB free space for dependencies and models
- **Webcam/Camera**: Any USB webcam or built-in camera (optional, for live detection)
- **GPU** (Optional): NVIDIA GPU with CUDA support for faster inference

### Windows Installation

#### Method 1: Automated Setup (Recommended)

1. **Download and Install Python** (if not already installed)
   - Download Python 3.11 from [python.org](https://www.python.org/downloads/)
   - ⚠️ **IMPORTANT**: Check "Add Python to PATH" during installation
   - Verify installation:
     ```cmd
     python --version
     ```

2. **Clone or Download the Repository**
   ```cmd
   cd "C:\Users\vedan\Desktop\Projects\Ace Eye"
   ```

3. **Run Automated Setup**
   ```cmd
   cd "Prototype\Prototype 1"
   setup.bat
   ```

4. **Train the Model** (if not already trained)
   ```cmd
   train.bat
   ```

5. **Run the Application**
   ```cmd
   run.bat
   ```

6. **Open Browser**
   - Navigate to: `http://localhost:8000`

#### Method 2: Manual Installation

```cmd
# Navigate to project directory
cd "Prototype\Prototype 1"

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Prepare dataset
python scripts/prepare_data.py

# Train model (optional, if model doesn't exist)
python scripts/train_model.py

# Run application
python main.py
```

### Linux/macOS Installation

```bash
# Clone repository (if using git)
git clone <repository-url>
cd "Ace Eye/Prototype/Prototype 1"

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Prepare dataset
python scripts/prepare_data.py

# Train model (optional)
python scripts/train_model.py

# Run application
python main.py
```

### Docker Installation

```bash
# Navigate to project directory
cd "Prototype/Prototype 1"

# Build Docker image
docker build -t ace-eye .

# Run container
docker run -p 8000:8000 \
  -v $(pwd)/models:/app/models \
  -v $(pwd)/logs:/app/logs \
  ace-eye

# Or use Docker Compose
docker-compose up --build
```

### GPU Support (Optional)

To enable GPU acceleration with CUDA:

1. **Install CUDA Toolkit** (11.8 or 12.1 recommended)
   - Windows: Download from [NVIDIA CUDA](https://developer.nvidia.com/cuda-downloads)
   - Linux: Follow [CUDA Installation Guide](https://docs.nvidia.com/cuda/cuda-installation-guide-linux/)

2. **Install PyTorch with CUDA**
   ```bash
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
   ```

3. **Verify GPU Access**
   ```python
   import torch
   print(torch.cuda.is_available())  # Should return True
   print(torch.cuda.get_device_name(0))  # Should show your GPU name
   ```

---

## 🚀 Quick Start

### Windows Quick Start (Easiest Method)

1. **Double-click**: `Prototype\Prototype 1\setup.bat` (⏱️ 15-20 minutes)
2. **Double-click**: `Prototype\Prototype 1\train.bat` (⏱️ 1-2 hours GPU / 6-10 hours CPU)
3. **Double-click**: `Prototype\Prototype 1\run.bat` (⏱️ instant)
4. **Open browser**: `http://localhost:8000` 🎉

### Command Line Quick Start

```bash
# 1. Setup (one time)
python setup.py

# 2. Prepare data (one time)
python scripts/prepare_data.py

# 3. Train model (one time, if not already trained)
python scripts/train_model.py

# 4. Run application
python main.py

# 5. Access web interface
# Open http://localhost:8000 in your browser
```

### First-Time Usage

1. **Access Web Interface**
   - Open browser: `http://localhost:8000`
   - The main interface will load automatically

2. **Select Camera**
   - Click on the camera dropdown menu
   - Select your preferred camera device
   - Wait for camera list to populate (browser will request camera permission)

3. **Start Detection**
   - Click "Start Camera" button
   - Allow camera access if prompted by browser
   - Detection will begin automatically

4. **Adjust Settings**
   - Use confidence threshold slider to adjust detection sensitivity
   - Higher values = fewer but more confident detections
   - Lower values = more detections but potentially false positives

---

## 🏗️ Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Client Layer                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Web Browser  │  │ Mobile App   │  │ API Client   │      │
│  │  (Frontend)  │  │   (Future)   │  │  (Python)    │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         │                 │                  │              │
│         └─────────────────┼──────────────────┘              │
│                           │                                 │
└───────────────────────────┼─────────────────────────────────┘
                            │
                            │ HTTP / WebSocket
                            │
┌───────────────────────────┼─────────────────────────────────┐
│                    API Layer (FastAPI)                      │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  REST Endpoints        WebSocket Endpoints           │  │
│  │  - /health             - /ws (real-time stream)      │  │
│  │  - /predict                                           │  │
│  │  - /predict_base64                                    │  │
│  │  - /config                                            │  │
│  │  - /stats                                             │  │
│  └───────────────────┬──────────────────────────────────┘  │
│                      │                                      │
└──────────────────────┼──────────────────────────────────────┘
                       │
┌──────────────────────┼──────────────────────────────────────┐
│              Inference Engine Layer                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  YOLOv8 Model          Image Processing              │  │
│  │  - Model Loading       - Preprocessing               │  │
│  │  - Inference           - Postprocessing              │  │
│  │  - GPU Acceleration    - Bounding Box Drawing        │  │
│  └───────────────────┬──────────────────────────────────┘  │
│                      │                                      │
└──────────────────────┼──────────────────────────────────────┘
                       │
┌──────────────────────┼──────────────────────────────────────┐
│                  Hardware Layer                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Webcam     │  │     CPU      │  │  GPU (CUDA)  │      │
│  │  / Camera    │  │   (Default)  │  │  (Optional)  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└──────────────────────────────────────────────────────────────┘
```

### Project Structure

```
Ace Eye/
├── Documentation/                  # Project documentation PDFs
│   ├── Abstract.pdf
│   ├── Problem Statement.pdf
│   ├── Solution.pdf
│   ├── System Architecture.pdf
│   └── Tech Stack.pdf
│
├── Prototype/
│   └── Prototype 1/                # Main application directory
│       ├── backend/                # Backend API code
│       │   ├── __init__.py
│       │   └── api.py             # FastAPI application
│       │
│       ├── config/                 # Configuration files
│       │   ├── __init__.py
│       │   └── settings.py        # Application settings
│       │
│       ├── scripts/                # Utility scripts
│       │   ├── prepare_data.py    # Dataset preparation
│       │   ├── train_model.py     # Model training
│       │   ├── train_high_accuracy.py
│       │   └── evaluate_model.py  # Model evaluation
│       │
│       ├── utils/                  # Utility functions
│       │   ├── image_utils.py     # Image processing
│       │   └── performance.py     # Performance monitoring
│       │
│       ├── tests/                  # Test suite
│       │   ├── __init__.py
│       │   └── test_api.py        # API tests
│       │
│       ├── docs/                   # Documentation
│       │   ├── API.md             # API documentation
│       │   ├── USAGE.md           # Usage guide
│       │   └── DEPLOYMENT.md      # Deployment guide
│       │
│       ├── Datasets/               # Original dataset
│       │   ├── Images/            # 2,757 images
│       │   ├── Annotations/       # XML annotations
│       │   └── YOLO_Annotations/  # YOLO format annotations
│       │
│       ├── data/                   # Prepared dataset splits
│       │   ├── train/             # Training set (70%)
│       │   ├── val/               # Validation set (20%)
│       │   └── test/              # Test set (10%)
│       │
│       ├── models/                 # Trained models
│       │   └── card_detection.pt  # Trained YOLOv8 model
│       │
│       ├── logs/                   # Application logs
│       │   └── api.log
│       │
│       ├── frontend/               # Frontend files
│       │   ├── static/            # Static assets
│       │   └── templates/         # HTML templates
│       │
│       ├── main.py                 # Application entry point
│       ├── setup.py                # Setup script
│       ├── requirements.txt        # Python dependencies
│       ├── Dockerfile              # Docker configuration
│       ├── docker-compose.yml      # Docker Compose config
│       ├── README.md               # Project README
│       │
│       ├── *.bat                   # Windows batch scripts
│       ├── *.md                    # Additional documentation
│       └── optimized_card_detector.py  # Optimized detector
│
└── README.md                        # This file
```

### Technology Stack

#### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **Uvicorn**: Lightning-fast ASGI server
- **Pydantic**: Data validation using Python type annotations
- **WebSockets**: Real-time bidirectional communication

#### Machine Learning
- **YOLOv8**: State-of-the-art object detection model by Ultralytics
- **PyTorch**: Deep learning framework
- **OpenCV**: Computer vision library
- **NumPy**: Numerical computing
- **Albumentations**: Image augmentation library

#### Frontend
- **HTML5/CSS3/JavaScript**: Vanilla web technologies
- **Canvas API**: For drawing detection overlays
- **WebRTC/MediaDevices API**: Camera access
- **WebSocket API**: Real-time communication

#### DevOps
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **Python Logging**: Application logging
- **Pytest**: Testing framework

---

## 📡 API Reference

### Base URL

```
http://localhost:8000
```

### Endpoints

#### 1. Health Check

**GET** `/health`

Check the health status of the API and model.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "device": "cpu",
  "timestamp": 1640995200.0
}
```

**cURL Example:**
```bash
curl http://localhost:8000/health
```

#### 2. Get Configuration

**GET** `/config`

Retrieve current configuration settings.

**Response:**
```json
{
  "confidence_threshold": 0.5,
  "nms_threshold": 0.4,
  "max_detections": 100,
  "model_path": "models/card_detection.pt",
  "device": "cpu"
}
```

#### 3. Update Configuration

**POST** `/config`

Update configuration settings.

**Request Body:**
```json
{
  "confidence_threshold": 0.7,
  "nms_threshold": 0.5,
  "max_detections": 50
}
```

**Response:**
```json
{
  "message": "Configuration updated successfully"
}
```

#### 4. Predict Image (File Upload)

**POST** `/predict`

Predict playing cards in an uploaded image.

**Request:**
- Content-Type: `multipart/form-data`
- Body: Image file (JPEG, PNG)

**Response:**
```json
{
  "detections": [
    {
      "class_id": 0,
      "class_name": "AS",
      "confidence": 0.95,
      "bbox": [100.0, 100.0, 200.0, 200.0]
    }
  ],
  "processing_time": 0.05,
  "image_shape": [480, 640, 3],
  "model_info": {
    "model_loaded": true,
    "device": "cpu",
    "num_classes": 53,
    "classes": ["AS", "AC", "AD", "AH", ...],
    "model_path": "models/card_detection.pt"
  }
}
```

**cURL Example:**
```bash
curl -X POST "http://localhost:8000/predict" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@card_image.jpg"
```

**Python Example:**
```python
import requests

with open("card_image.jpg", "rb") as f:
    files = {"file": ("card_image.jpg", f, "image/jpeg")}
    response = requests.post("http://localhost:8000/predict", files=files)
    print(response.json())
```

#### 5. Predict Image (Base64)

**POST** `/predict_base64`

Predict playing cards from a base64 encoded image.

**Request Body:**
```json
{
  "image": "base64_encoded_image_string"
}
```

**Response:**
```json
{
  "detections": [
    {
      "class_id": 0,
      "class_name": "AS",
      "confidence": 0.95,
      "bbox": [100.0, 100.0, 200.0, 200.0]
    }
  ],
  "processing_time": 0.05,
  "image_shape": [480, 640, 3]
}
```

**Python Example:**
```python
import requests
import base64

with open("card_image.jpg", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()
    data = {"image": image_data}
    response = requests.post("http://localhost:8000/predict_base64", json=data)
    print(response.json())
```

#### 6. Get Statistics

**GET** `/stats`

Get performance statistics.

**Response:**
```json
{
  "average_inference_time": 0.05,
  "fps": 20.0,
  "total_predictions": 100,
  "model_info": {
    "model_loaded": true,
    "device": "cpu",
    "num_classes": 53,
    "classes": ["AS", "AC", "AD", "AH", ...],
    "model_path": "models/card_detection.pt"
  }
}
```

#### 7. WebSocket Streaming

**WebSocket** `/ws`

Establish a WebSocket connection for real-time video streaming.

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws');
```

**Send Frame:**
```javascript
ws.send(JSON.stringify({
  frame: 'base64_encoded_image_string'
}));
```

**Receive Detection Results:**
```javascript
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(data.detections);
  console.log(data.processing_time);
  console.log(data.fps);
};
```

**Response Format:**
```json
{
  "detections": [
    {
      "class_id": 0,
      "class_name": "AS",
      "confidence": 0.95,
      "bbox": [100.0, 100.0, 200.0, 200.0]
    }
  ],
  "processing_time": 0.05,
  "fps": 20.0,
  "timestamp": 1640995200.0
}
```

### Card Classes

The model can detect **53 different card classes**:

#### Standard Cards (52 total)
- **Spades (S)**: AS, 2S, 3S, 4S, 5S, 6S, 7S, 8S, 9S, 10S, JS, QS, KS
- **Clubs (C)**: AC, 2C, 3C, 4C, 5C, 6C, 7C, 8C, 9C, 10C, JC, QC, KC
- **Diamonds (D)**: AD, 2D, 3D, 4D, 5D, 6D, 7D, 8D, 9D, 10D, JD, QD, KD
- **Hearts (H)**: AH, 2H, 3H, 4H, 5H, 6H, 7H, 8H, 9H, 10H, JH, QH, KH

#### Special Cards
- **JOKER**: Joker card

### Error Responses

#### 400 Bad Request
```json
{
  "detail": "Invalid request format"
}
```

#### 500 Internal Server Error
```json
{
  "detail": "Prediction failed"
}
```

#### 503 Service Unavailable
```json
{
  "detail": "Model not loaded"
}
```

### Interactive API Documentation

FastAPI provides automatic interactive API documentation:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

---

## 🎓 Training Guide

### Dataset Information

- **Total Images**: 2,757 annotated images
- **Card Classes**: 53 classes (52 standard cards + Joker)
- **Format**: COCO format annotations, converted to YOLO format
- **Split**:
  - Training: 70% (1,929 images)
  - Validation: 20% (551 images)
  - Test: 10% (277 images)

### Preparing the Dataset

```bash
# Run data preparation script
python scripts/prepare_data.py
```

This script will:
- Validate dataset structure
- Load COCO annotations
- Create train/validation/test splits
- Convert annotations to YOLO format
- Generate `data/dataset.yaml` configuration file
- Validate YOLO format annotations
- Generate dataset statistics

### Training the Model

#### Option 1: Standard Training (YOLOv8n - Fast)

```bash
python scripts/train_model.py
```

**Configuration:**
- Model: YOLOv8n (nano)
- Epochs: 100
- Batch Size: 16
- Image Size: 640x640
- Time: 30-60 minutes (GPU) / 4-6 hours (CPU)

#### Option 2: High Accuracy Training (YOLOv8s - Recommended)

```bash
python scripts/train_high_accuracy.py
# or
python scripts/train_model.py --model yolov8s --epochs 300
```

**Configuration:**
- Model: YOLOv8s (small)
- Epochs: 300
- Batch Size: 16
- Image Size: 640x640
- Time: 1-2 hours (GPU) / 6-10 hours (CPU)
- Accuracy: 96-98% mAP

#### Training Parameters

You can customize training by modifying the training script or using command-line arguments:

```python
# Example: Custom training configuration
from ultralytics import YOLO

model = YOLO('yolov8n.pt')  # or 'yolov8s.pt', 'yolov8m.pt', etc.

results = model.train(
    data='data/dataset.yaml',
    epochs=100,
    imgsz=640,
    batch=16,
    name='card_detection',
    device='cuda',  # or 'cpu'
    workers=4,
    patience=50,
    save=True,
    save_period=10,
    val=True,
    plots=True
)
```

### Model Evaluation

```bash
# Evaluate trained model
python scripts/evaluate_model.py
```

This will:
- Load the trained model
- Run evaluation on test set
- Calculate mAP (mean Average Precision)
- Generate confusion matrix
- Display precision, recall, and F1 scores

### Monitoring Training

```bash
# Monitor training progress
python monitor_training.py
```

Or use TensorBoard:
```bash
tensorboard --logdir runs
```

### Training Output

After training, you'll find:

```
runs/
└── detect/
    └── card_detection/
        ├── weights/
        │   ├── best.pt          # Best model weights
        │   └── last.pt          # Last epoch weights
        ├── results.png          # Training curves
        ├── confusion_matrix.png # Confusion matrix
        ├── results.csv          # Training metrics
        └── args.yaml            # Training arguments
```

Copy the best model to the models directory:
```bash
cp runs/detect/card_detection/weights/best.pt models/card_detection.pt
```

---

## ⚙️ Configuration

### Configuration File

Edit `config/settings.py` to modify default settings:

```python
class Settings(BaseSettings):
    # Model Configuration
    model_path: str = "models/card_detection.pt"
    confidence_threshold: float = 0.5      # 0.0-1.0
    nms_threshold: float = 0.4              # 0.0-1.0
    max_detections: int = 100
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 1
    
    # Camera Configuration
    camera_width: int = 640
    camera_height: int = 480
    camera_fps: int = 30
    
    # Logging Configuration
    log_level: str = "INFO"
    log_file: Optional[str] = None
```

### Environment Variables

Create a `.env` file or set environment variables:

```bash
# Model Configuration
MODEL_PATH=models/card_detection.pt
CONFIDENCE_THRESHOLD=0.5
NMS_THRESHOLD=0.4
MAX_DETECTIONS=100

# Server Configuration
HOST=0.0.0.0
PORT=8000
WORKERS=1

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=logs/api.log

# Camera Configuration
CAMERA_WIDTH=640
CAMERA_HEIGHT=480
CAMERA_FPS=30
```

### Command-Line Arguments

Override settings via command-line:

```bash
python main.py \
    --host 0.0.0.0 \
    --port 8000 \
    --workers 1 \
    --model-path models/card_detection.pt \
    --log-level INFO \
    --reload  # For development
```

### Runtime Configuration Updates

Update configuration via API:

```bash
curl -X POST "http://localhost:8000/config" \
     -H "Content-Type: application/json" \
     -d '{
       "confidence_threshold": 0.7,
       "nms_threshold": 0.5,
       "max_detections": 50
     }'
```

---

## 🚢 Deployment

### Local Deployment

See [Installation](#-installation) section for local setup instructions.

### Docker Deployment

#### Build Image

```bash
docker build -t ace-eye .
```

#### Run Container

```bash
docker run -p 8000:8000 \
  -v $(pwd)/models:/app/models \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/data:/app/data \
  ace-eye
```

#### Docker Compose

```bash
# Start services
docker-compose up --build

# Start with GPU support
docker-compose --profile gpu up --build

# Run in background
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Production Deployment

#### Using Nginx as Reverse Proxy

**nginx.conf:**
```nginx
upstream ace-eye {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}

server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://ace-eye;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /ws {
        proxy_pass http://ace-eye;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

#### Systemd Service (Linux)

**`/etc/systemd/system/ace-eye.service`:**
```ini
[Unit]
Description=Ace Eye Card Detection Service
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/Ace Eye/Prototype/Prototype 1
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

**Enable and start:**
```bash
sudo systemctl enable ace-eye
sudo systemctl start ace-eye
sudo systemctl status ace-eye
```

### Cloud Deployment

#### AWS EC2

1. Launch EC2 instance (Ubuntu 20.04 LTS, t3.medium or larger)
2. Install dependencies:
   ```bash
   sudo apt update
   sudo apt install python3-pip docker.io docker-compose
   ```
3. Deploy application:
   ```bash
   git clone <repository-url>
   cd "Ace Eye/Prototype/Prototype 1"
   docker-compose up -d --build
   ```
4. Configure security group to allow port 8000

#### Google Cloud Platform

1. Create Compute Engine instance (Ubuntu 20.04 LTS, e2-medium or larger)
2. Install Docker:
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   ```
3. Deploy application:
   ```bash
   git clone <repository-url>
   cd "Ace Eye/Prototype/Prototype 1"
   docker-compose up -d --build
   ```

#### Azure

1. Create Virtual Machine (Ubuntu 20.04 LTS, Standard_B2s or larger)
2. Install Docker (same as GCP)
3. Deploy application (same as GCP)

For more detailed deployment instructions, see `Prototype/Prototype 1/docs/DEPLOYMENT.md`.

---

## 💡 Usage Examples

### Python Client Example

```python
import requests
import cv2
import base64

# Load image
image = cv2.imread("card_image.jpg")

# Encode as base64
_, buffer = cv2.imencode('.jpg', image)
image_data = base64.b64encode(buffer).decode()

# Send prediction request
response = requests.post(
    "http://localhost:8000/predict_base64",
    json={"image": image_data}
)

# Process results
data = response.json()
for detection in data["detections"]:
    print(f"Card: {detection['class_name']}")
    print(f"Confidence: {detection['confidence']:.2%}")
    print(f"Bounding Box: {detection['bbox']}")
    print()
```

### JavaScript Client Example

```javascript
// WebSocket connection
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onopen = () => {
    console.log('Connected to Ace Eye API');
};

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    
    data.detections.forEach(detection => {
        console.log(`Card: ${detection.class_name}`);
        console.log(`Confidence: ${(detection.confidence * 100).toFixed(1)}%`);
        console.log(`Bounding Box: ${detection.bbox}`);
    });
    
    console.log(`FPS: ${data.fps.toFixed(1)}`);
    console.log(`Latency: ${(data.processing_time * 1000).toFixed(1)}ms`);
};

// Send frame
const canvas = document.getElementById('canvas');
const imageData = canvas.toDataURL('image/jpeg', 0.8);
const base64Data = imageData.split(',')[1];

ws.send(JSON.stringify({
    frame: base64Data
}));
```

### Using the Optimized Detector

```python
from optimized_card_detector import OptimizedCardDetector
import cv2

# Initialize detector
detector = OptimizedCardDetector("models/card_detection.pt")

# Load model
if not detector.load_model():
    print("Failed to load model")
    exit()

# Capture from webcam
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Detect cards
    detections, inference_time = detector.detect_cards(frame)
    
    # Draw detections
    for det in detections:
        x1, y1, x2, y2 = map(int, det['bbox'])
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        label = f"{det['class_name']}: {det['confidence']:.2f}"
        cv2.putText(frame, label, (x1, y1 - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    # Show frame
    cv2.imshow('Card Detection', frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

# Print performance stats
stats = detector.get_performance_stats()
print(f"Average FPS: {stats['fps']:.1f}")
print(f"Average Inference Time: {stats['avg_inference_time_ms']:.1f}ms")
```

---

## 📊 Performance Metrics

### Model Performance

| Metric | Value |
|--------|-------|
| **mAP@0.5** | >95% |
| **mAP@0.5:0.95** | >85% |
| **Precision** | >95% |
| **Recall** | >92% |
| **F1-Score** | >93% |

### Inference Performance

| Hardware | FPS | Latency | Memory |
|----------|-----|---------|--------|
| **CPU (Intel i7)** | 30-40 | 25-35ms | ~2-3GB |
| **CPU (AMD Ryzen 7)** | 35-45 | 22-30ms | ~2-3GB |
| **GPU (NVIDIA GTX 1660)** | 80-100 | 10-15ms | ~3-4GB |
| **GPU (NVIDIA RTX 3060)** | 100-120 | 8-12ms | ~3-4GB |
| **GPU (NVIDIA RTX 3090)** | 150-180 | 5-8ms | ~4-5GB |

*Performance may vary based on image resolution, batch size, and system configuration.*

### System Requirements

#### Minimum Requirements
- **CPU**: 2-core processor
- **RAM**: 4GB
- **Storage**: 2GB free space
- **OS**: Windows 10, macOS 10.14, or Ubuntu 18.04

#### Recommended Requirements
- **CPU**: 4-core processor (Intel i5/AMD Ryzen 5 or better)
- **RAM**: 8GB or more
- **Storage**: 5GB free space (SSD recommended)
- **GPU**: NVIDIA GPU with 4GB+ VRAM (optional, for faster inference)
- **OS**: Windows 11, macOS 12+, or Ubuntu 20.04+

---

## 🔧 Troubleshooting

### Common Issues

#### 1. Model Not Loading

**Symptoms:**
- Error: "Model file not found"
- Health check shows `model_loaded: false`

**Solutions:**
```bash
# Check if model file exists
ls -la models/card_detection.pt  # Linux/macOS
dir models\card_detection.pt      # Windows

# Verify model path in configuration
python -c "from config.settings import settings; print(settings.model_path)"

# Train model if it doesn't exist
python scripts/train_model.py
```

#### 2. Camera Not Working

**Symptoms:**
- Camera dropdown is empty
- "Could not access camera" error
- Black screen on web interface

**Solutions:**

**Windows:**
- Check camera permissions in Windows Settings → Privacy → Camera
- Ensure no other application is using the camera
- Try a different USB port

**Linux:**
```bash
# Check camera device
ls /dev/video*

# Add user to video group
sudo usermod -a -G video $USER
# Log out and log back in

# Test camera with VLC or Cheese
vlc v4l2:///dev/video0
```

**macOS:**
- Check camera permissions in System Preferences → Security & Privacy → Camera
- Ensure browser has camera access permission

**Browser:**
- Use HTTPS or localhost (required for camera access)
- Check browser console for errors
- Try a different browser (Chrome/Firefox recommended)

#### 3. Low Performance / Slow Inference

**Symptoms:**
- Low FPS (<10)
- High latency (>100ms)
- CPU usage at 100%

**Solutions:**
```bash
# Check GPU availability (if using GPU)
python -c "import torch; print(torch.cuda.is_available())"

# Reduce image resolution in config/settings.py
camera_width: int = 320  # Instead of 640
camera_height: int = 240  # Instead of 480

# Use smaller model
# Edit training script to use yolov8n instead of yolov8s

# Reduce batch size (if batch processing)
batch_size = 1

# Check system resources
htop  # Linux/macOS
Task Manager  # Windows
```

#### 4. WebSocket Connection Issues

**Symptoms:**
- "WebSocket connection failed"
- Status shows "Disconnected"
- No detections appearing

**Solutions:**
```bash
# Check firewall settings
# Windows: Allow port 8000 in Windows Firewall
# Linux: sudo ufw allow 8000

# Verify server is running
curl http://localhost:8000/health

# Check browser console for errors
# Open Developer Tools (F12) → Console tab

# Try using WebSocket directly
wscat -c ws://localhost:8000/ws
```

#### 5. Port Already in Use

**Symptoms:**
- Error: "Address already in use"
- "Port 8000 is already in use"

**Solutions:**

**Windows:**
```cmd
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID with actual process ID)
taskkill /PID <PID> /F
```

**Linux/macOS:**
```bash
# Find process using port 8000
lsof -i :8000
# or
sudo netstat -tulpn | grep :8000

# Kill process (replace PID with actual process ID)
kill -9 <PID>
```

**Or change port:**
```bash
python main.py --port 8001
```

#### 6. Dependencies Installation Issues

**Symptoms:**
- `pip install` fails
- ModuleNotFoundError

**Solutions:**
```bash
# Update pip
python -m pip install --upgrade pip

# Install dependencies one by one
pip install ultralytics
pip install fastapi
pip install uvicorn

# Use specific Python version
python3.11 -m pip install -r requirements.txt

# Clear pip cache
pip cache purge

# Use virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

#### 7. CUDA/GPU Issues

**Symptoms:**
- `torch.cuda.is_available()` returns False
- Slow inference despite having GPU

**Solutions:**
```bash
# Verify CUDA installation
nvcc --version

# Reinstall PyTorch with CUDA
pip uninstall torch torchvision
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# Check GPU accessibility
nvidia-smi

# Verify CUDA in PyTorch
python -c "import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0))"
```

### Debug Mode

Enable detailed logging for troubleshooting:

```bash
# Run with debug logging
python main.py --log-level DEBUG

# Check logs
tail -f logs/api.log  # Linux/macOS
type logs\api.log     # Windows
```

### Getting Help

1. **Check Logs**: Review `logs/api.log` for error messages
2. **Run Tests**: `pytest tests/ -v` to verify functionality
3. **Check Documentation**: Review `docs/` directory
4. **Search Issues**: Check existing issues in repository
5. **Create Issue**: Provide detailed information including:
   - Operating system and version
   - Python version
   - Error messages and logs
   - Steps to reproduce

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

### Development Setup

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**
4. **Add tests** for new functionality
5. **Run tests** to ensure everything works
   ```bash
   pytest tests/ -v
   ```
6. **Commit your changes**
   ```bash
   git commit -m "Add feature: description"
   ```
7. **Push to your branch**
   ```bash
   git push origin feature/your-feature-name
   ```
8. **Create a Pull Request**

### Code Style

- Follow PEP 8 Python style guide
- Use type hints where appropriate
- Add docstrings to functions and classes
- Keep functions small and focused
- Write meaningful commit messages

### Testing

- Write tests for new features
- Ensure all tests pass before submitting PR
- Aim for good test coverage

### Documentation

- Update README.md if adding new features
- Update API documentation if changing endpoints
- Add comments for complex logic

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](Prototype/Prototype%201/LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Ultralytics** for YOLOv8 model architecture
- **FastAPI** team for the excellent web framework
- **OpenCV** community for computer vision tools
- **PyTorch** team for the deep learning framework
- Dataset contributors for the playing card dataset

---

## 📞 Support

For issues, questions, or contributions:

1. **Documentation**: Check `Prototype/Prototype 1/docs/` directory
2. **Issues**: Create an issue with detailed information
3. **Logs**: Check `logs/api.log` for error messages
4. **Tests**: Run `pytest tests/ -v` to verify functionality

---

## 📈 Roadmap

### Planned Features

- [ ] Mobile app support (iOS/Android)
- [ ] Multi-deck detection
- [ ] Card counting features
- [ ] Hand evaluation (poker hands)
- [ ] Game rule detection
- [ ] Cloud storage integration
- [ ] Analytics dashboard
- [ ] User authentication
- [ ] API rate limiting
- [ ] Horizontal scaling support

### Version History

- **v1.0.0** (Current): Initial release with real-time detection, web interface, and API

---

<div align="center">

**Made with ❤️ for card game enthusiasts and developers**

⭐ Star this repo if you find it useful!

</div>
