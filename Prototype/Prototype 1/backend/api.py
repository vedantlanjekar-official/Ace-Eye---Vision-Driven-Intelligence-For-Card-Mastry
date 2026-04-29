"""
FastAPI backend for CardVision AI.
Provides REST API endpoints and WebSocket for real-time card detection.
"""

import asyncio
import base64
import io
import json
import time
from pathlib import Path
from typing import List, Dict, Optional, Any
import cv2
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from ultralytics import YOLO
from loguru import logger
import uvicorn

from config.settings import settings, CARD_CLASSES, ensure_directories


# Pydantic models for API requests/responses
class DetectionResult(BaseModel):
    """Single detection result."""
    class_id: int
    class_name: str
    confidence: float
    bbox: List[float]  # [x1, y1, x2, y2]
    
class PredictionResponse(BaseModel):
    """Prediction response model."""
    detections: List[DetectionResult]
    processing_time: float
    image_shape: List[int]
    model_info: Dict[str, Any]

class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    model_loaded: bool
    device: str
    timestamp: float

class ConfigUpdate(BaseModel):
    """Configuration update model."""
    confidence_threshold: Optional[float] = None
    nms_threshold: Optional[float] = None
    max_detections: Optional[int] = None


class CardDetectionAPI:
    """Main API class for card detection."""
    
    def __init__(self):
        self.app = FastAPI(
            title="CardVision AI API",
            description="Real-time playing card detection API",
            version="1.0.0"
        )
        
        self.model = None
        self.model_loaded = False
        self.device = "cpu"
        
        # WebSocket connection manager
        self.active_connections: List[WebSocket] = []
        
        # Performance tracking
        self.inference_times = []
        self.fps_counter = 0
        self.last_fps_time = time.time()
        
        self._setup_middleware()
        self._setup_routes()
        
    def _setup_middleware(self):
        """Setup CORS and other middleware."""
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
    def _setup_routes(self):
        """Setup API routes."""
        
        @self.app.on_event("startup")
        async def startup_event():
            """Initialize model on startup."""
            await self.load_model()
            
        @self.app.get("/", response_class=HTMLResponse)
        async def root():
            """Serve the main web interface."""
            return self._get_html_template()
            
        @self.app.get("/health", response_model=HealthResponse)
        async def health_check():
            """Health check endpoint."""
            return HealthResponse(
                status="healthy" if self.model_loaded else "unhealthy",
                model_loaded=self.model_loaded,
                device=self.device,
                timestamp=time.time()
            )
            
        @self.app.post("/predict", response_model=PredictionResponse)
        async def predict_image(file: UploadFile = File(...)):
            """Predict cards in uploaded image."""
            if not self.model_loaded:
                raise HTTPException(status_code=503, detail="Model not loaded")
                
            try:
                # Read and decode image
                image_data = await file.read()
                image = self._decode_image(image_data)
                
                # Run prediction
                start_time = time.time()
                detections = self._predict_image(image)
                processing_time = time.time() - start_time
                
                # Track performance
                self._track_performance(processing_time)
                
                return PredictionResponse(
                    detections=detections,
                    processing_time=processing_time,
                    image_shape=list(image.shape),
                    model_info=self._get_model_info()
                )
                
            except Exception as e:
                logger.error(f"Prediction error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
                
        @self.app.post("/predict_base64")
        async def predict_base64(data: Dict[str, str]):
            """Predict cards from base64 encoded image."""
            if not self.model_loaded:
                raise HTTPException(status_code=503, detail="Model not loaded")
                
            try:
                # Decode base64 image
                image_data = base64.b64decode(data["image"])
                image = self._decode_image(image_data)
                
                # Run prediction
                start_time = time.time()
                detections = self._predict_image(image)
                processing_time = time.time() - start_time
                
                return {
                    "detections": [det.dict() for det in detections],
                    "processing_time": processing_time,
                    "image_shape": list(image.shape)
                }
                
            except Exception as e:
                logger.error(f"Base64 prediction error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
                
        @self.app.get("/config")
        async def get_config():
            """Get current configuration."""
            return {
                "confidence_threshold": settings.confidence_threshold,
                "nms_threshold": settings.nms_threshold,
                "max_detections": settings.max_detections,
                "model_path": settings.model_path,
                "device": self.device
            }
            
        @self.app.post("/config")
        async def update_config(config: ConfigUpdate):
            """Update configuration."""
            if config.confidence_threshold is not None:
                settings.confidence_threshold = config.confidence_threshold
            if config.nms_threshold is not None:
                settings.nms_threshold = config.nms_threshold
            if config.max_detections is not None:
                settings.max_detections = config.max_detections
                
            return {"message": "Configuration updated successfully"}
            
        @self.app.get("/stats")
        async def get_stats():
            """Get performance statistics."""
            avg_inference_time = np.mean(self.inference_times) if self.inference_times else 0
            fps = self._calculate_fps()
            
            return {
                "average_inference_time": avg_inference_time,
                "fps": fps,
                "total_predictions": len(self.inference_times),
                "model_info": self._get_model_info()
            }
            
        @self.app.websocket("/ws")
        async def websocket_endpoint(websocket: WebSocket):
            """WebSocket endpoint for real-time video streaming."""
            await websocket.accept()
            self.active_connections.append(websocket)
            
            try:
                frame_count = 0
                while True:
                    # Receive frame data
                    data = await websocket.receive_text()
                    frame_data = json.loads(data)
                    
                    # Check if frame key exists
                    if "frame" not in frame_data:
                        logger.warning(f"Received data without 'frame' key: {list(frame_data.keys())}")
                        continue
                    
                    frame_count += 1
                    
                    # Decode base64 frame
                    image_data = base64.b64decode(frame_data["frame"])
                    image = self._decode_image(image_data)
                    
                    # Log every 30 frames (once per second at 30 FPS)
                    if frame_count % 30 == 0:
                        logger.info(f"Processing frame {frame_count}, image shape: {image.shape}")
                    
                    # Run prediction
                    start_time = time.time()
                    detections = self._predict_image(image)
                    processing_time = time.time() - start_time
                    
                    # Log detections
                    if len(detections) > 0 or frame_count % 30 == 0:
                        logger.info(f"Frame {frame_count}: {len(detections)} detections, time: {processing_time*1000:.1f}ms")
                        for det in detections:
                            logger.info(f"  → {det.class_name} ({det.confidence:.2f})")
                    
                    # Send results back
                    response = {
                        "detections": [det.dict() for det in detections],
                        "processing_time": processing_time,
                        "fps": self._calculate_fps(),
                        "timestamp": time.time()
                    }
                    
                    await websocket.send_text(json.dumps(response))
                    
            except WebSocketDisconnect:
                self.active_connections.remove(websocket)
                logger.info("WebSocket client disconnected")
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                self.active_connections.remove(websocket)
                
    async def load_model(self):
        """Load the YOLO model."""
        try:
            logger.info("Loading YOLO model...")
            
            # Check if model file exists
            model_path = Path(settings.model_path)
            if not model_path.exists():
                logger.warning(f"Model file not found at {model_path}, using pretrained model")
                self.model = YOLO("yolov8n.pt")
            else:
                self.model = YOLO(str(model_path))
                
            # Set device
            self.device = str(self.model.device)
            self.model_loaded = True
            
            logger.info(f"Model loaded successfully on device: {self.device}")
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            self.model_loaded = False
            
    def _decode_image(self, image_data: bytes) -> np.ndarray:
        """Decode image from bytes."""
        nparr = np.frombuffer(image_data, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise ValueError("Could not decode image")
            
        return image
        
    def _predict_image(self, image: np.ndarray) -> List[DetectionResult]:
        """Run prediction on image."""
        if not self.model_loaded:
            return []
            
        # Run inference
        results = self.model(
            image,
            conf=settings.confidence_threshold,
            iou=settings.nms_threshold,
            max_det=settings.max_detections,
            verbose=False
        )
        
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    # Extract box data
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = float(box.conf[0].cpu().numpy())
                    class_id = int(box.cls[0].cpu().numpy())
                    
                    # Get class name
                    class_name = CARD_CLASSES[class_id] if class_id < len(CARD_CLASSES) else "Unknown"
                    
                    detections.append(DetectionResult(
                        class_id=class_id,
                        class_name=class_name,
                        confidence=confidence,
                        bbox=[float(x1), float(y1), float(x2), float(y2)]
                    ))
                    
        return detections
        
    def _track_performance(self, inference_time: float):
        """Track inference performance."""
        self.inference_times.append(inference_time)
        
        # Keep only last 100 inference times
        if len(self.inference_times) > 100:
            self.inference_times = self.inference_times[-100:]
            
        self.fps_counter += 1
        
    def _calculate_fps(self) -> float:
        """Calculate current FPS."""
        current_time = time.time()
        time_diff = current_time - self.last_fps_time
        
        if time_diff >= 1.0:  # Update FPS every second
            fps = self.fps_counter / time_diff
            self.fps_counter = 0
            self.last_fps_time = current_time
            return fps
            
        return 0.0
        
    def _get_model_info(self) -> Dict[str, Any]:
        """Get model information."""
        return {
            "model_loaded": self.model_loaded,
            "device": self.device,
            "num_classes": len(CARD_CLASSES),
            "classes": CARD_CLASSES,
            "model_path": settings.model_path
        }
        
    def _get_html_template(self) -> str:
        """Get HTML template for the web interface."""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CardVision AI</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            padding: 20px;
        }
        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 30px;
        }
        .controls {
            display: flex;
            gap: 20px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        .control-group {
            display: flex;
            flex-direction: column;
            gap: 5px;
        }
        label {
            font-weight: bold;
            color: #555;
        }
        input, button {
            padding: 8px 12px;
            border: 1px solid #ddd;
            border-radius: 4px;
        }
        button {
            background: #007bff;
            color: white;
            border: none;
            cursor: pointer;
            font-weight: bold;
        }
        button:hover {
            background: #0056b3;
        }
        button:disabled {
            background: #ccc;
            cursor: not-allowed;
        }
        .video-container {
            position: relative;
            margin-bottom: 20px;
        }
        #video {
            width: 100%;
            max-width: 640px;
            height: auto;
            border: 2px solid #ddd;
            border-radius: 8px;
        }
        .canvas-overlay {
            position: absolute;
            top: 0;
            left: 0;
            pointer-events: none;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        .stat-card {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
        }
        .stat-value {
            font-size: 24px;
            font-weight: bold;
            color: #007bff;
        }
        .stat-label {
            color: #666;
            margin-top: 5px;
        }
        .detections {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            max-height: 300px;
            overflow-y: auto;
        }
        .detection-item {
            background: white;
            padding: 10px;
            margin-bottom: 10px;
            border-radius: 5px;
            border-left: 4px solid #007bff;
        }
        .detection-class {
            font-weight: bold;
            color: #333;
        }
        .detection-confidence {
            color: #666;
            font-size: 14px;
        }
        .status {
            padding: 10px;
            border-radius: 5px;
            margin-bottom: 20px;
            text-align: center;
            font-weight: bold;
        }
        .status.connected {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .status.disconnected {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🃏 CardVision AI</h1>
        
        <div id="status" class="status disconnected">Disconnected</div>
        
        <div class="controls">
            <div class="control-group">
                <label for="camera-select">Select Camera:</label>
                <div style="display: flex; gap: 5px;">
                    <select id="camera-select" style="padding: 8px; border: 1px solid #ddd; border-radius: 4px; flex: 1;">
                        <option value="">Loading cameras...</option>
                    </select>
                    <button id="refresh-cameras-btn" style="padding: 8px 12px; background: #28a745; color: white; border: none; border-radius: 4px; cursor: pointer;" title="Refresh camera list">🔄</button>
                </div>
            </div>
            <div class="control-group">
                <label for="confidence">Confidence Threshold:</label>
                <input type="range" id="confidence" min="0.1" max="1.0" step="0.1" value="0.5">
                <span id="confidence-value">0.5</span>
            </div>
            <div class="control-group">
                <button id="start-btn">Start Camera</button>
                <button id="stop-btn" disabled>Stop Camera</button>
            </div>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-value" id="fps">0</div>
                <div class="stat-label">FPS</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="latency">0</div>
                <div class="stat-label">Latency (ms)</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="detections-count">0</div>
                <div class="stat-label">Detections</div>
            </div>
        </div>
        
        <div class="video-container">
            <video id="video" autoplay muted></video>
            <canvas id="canvas" class="canvas-overlay"></canvas>
        </div>
        
        <div class="detections">
            <h3>Recent Detections</h3>
            <div id="detections-list"></div>
        </div>
    </div>

    <script>
        let ws = null;
        let stream = null;
        let isStreaming = false;
        let availableCameras = [];
        let frameInterval = null;
        
        const video = document.getElementById('video');
        const canvas = document.getElementById('canvas');
        const ctx = canvas.getContext('2d');
        const status = document.getElementById('status');
        const startBtn = document.getElementById('start-btn');
        const stopBtn = document.getElementById('stop-btn');
        const cameraSelect = document.getElementById('camera-select');
        const refreshCamerasBtn = document.getElementById('refresh-cameras-btn');
        const confidenceSlider = document.getElementById('confidence');
        const confidenceValue = document.getElementById('confidence-value');
        const fpsElement = document.getElementById('fps');
        const latencyElement = document.getElementById('latency');
        const detectionsCountElement = document.getElementById('detections-count');
        const detectionsList = document.getElementById('detections-list');
        
        // Load available cameras on page load
        async function loadCameras() {
            try {
                // Check if mediaDevices is available
                if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
                    throw new Error('Camera API not supported in this browser. Please use Chrome, Firefox, or Edge.');
                }
                
                // Request camera permission first to get labels
                try {
                    const tempStream = await navigator.mediaDevices.getUserMedia({ 
                        video: { 
                            width: { ideal: 640 }, 
                            height: { ideal: 480 } 
                        } 
                    });
                    tempStream.getTracks().forEach(track => track.stop());
                } catch (permError) {
                    console.warn('Camera permission error (this is OK if no cameras available):', permError);
                    // Continue anyway - we can still try to enumerate devices
                }
                
                // Enumerate devices
                const devices = await navigator.mediaDevices.enumerateDevices();
                availableCameras = devices.filter(device => device.kind === 'videoinput');
                
                cameraSelect.innerHTML = '';
                
                if (availableCameras.length === 0) {
                    cameraSelect.innerHTML = '<option value="">No cameras found. Please connect a camera and refresh.</option>';
                    console.warn('No cameras found');
                    return;
                }
                
                // Add camera options
                availableCameras.forEach((camera, index) => {
                    const option = document.createElement('option');
                    option.value = camera.deviceId;
                    option.text = camera.label || `Camera ${index + 1}`;
                    cameraSelect.appendChild(option);
                });
                
                // If only one camera and no label, just use it
                if (availableCameras.length === 1 && !availableCameras[0].label) {
                    cameraSelect.value = availableCameras[0].deviceId;
                }
                
                console.log('Available cameras:', availableCameras);
            } catch (error) {
                console.error('Error loading cameras:', error);
                let errorMsg = 'Error loading cameras';
                
                if (error.name === 'NotAllowedError' || error.name === 'PermissionDeniedError') {
                    errorMsg = 'Camera permission denied. Please allow camera access and refresh.';
                } else if (error.name === 'NotFoundError' || error.name === 'DevicesNotFoundError') {
                    errorMsg = 'No cameras found. Please connect a camera device.';
                } else if (error.name === 'NotReadableError' || error.name === 'TrackStartError') {
                    errorMsg = 'Camera is being used by another application. Please close other apps using the camera.';
                } else if (error.message) {
                    errorMsg = error.message;
                }
                
                cameraSelect.innerHTML = `<option value="">${errorMsg}</option>`;
                alert(errorMsg + '\\n\\nTroubleshooting:\\n1. Check if a camera is connected\\n2. Allow camera permissions in browser settings\\n3. Close other apps using the camera\\n4. Refresh the page');
            }
        }
        
        // Load cameras when page loads
        window.addEventListener('load', loadCameras);
        
        // Refresh cameras button
        refreshCamerasBtn.addEventListener('click', () => {
            cameraSelect.innerHTML = '<option value="">Refreshing cameras...</option>';
            loadCameras();
        });
        
        // Update confidence display
        confidenceSlider.addEventListener('input', (e) => {
            confidenceValue.textContent = e.target.value;
            if (ws) {
                ws.send(JSON.stringify({
                    type: 'config',
                    confidence_threshold: parseFloat(e.target.value)
                }));
            }
        });
        
        // Start camera
        startBtn.addEventListener('click', async () => {
            try {
                const selectedDeviceId = cameraSelect.value;
                
                if (!selectedDeviceId) {
                    alert('Please select a camera from the dropdown first!\\n\\nIf no cameras appear, try:\\n1. Refresh the page\\n2. Allow camera permissions\\n3. Check if camera is connected');
                    return;
                }
                
                console.log('Starting camera with device ID:', selectedDeviceId);
                
                // Request the selected camera with fallback options
                let constraints = {
                    video: {
                        deviceId: { exact: selectedDeviceId },
                        width: { ideal: 640 },
                        height: { ideal: 480 }
                    }
                };
                
                try {
                    stream = await navigator.mediaDevices.getUserMedia(constraints);
                } catch (exactError) {
                    // If exact device ID fails, try without exact constraint
                    console.warn('Exact device ID failed, trying fallback:', exactError);
                    constraints = {
                        video: {
                            deviceId: selectedDeviceId,
                            width: { ideal: 640 },
                            height: { ideal: 480 }
                        }
                    };
                    stream = await navigator.mediaDevices.getUserMedia(constraints);
                }
                
                video.srcObject = stream;
                
                // Wait for video to be ready with timeout
                await new Promise((resolve, reject) => {
                    const timeout = setTimeout(() => {
                        reject(new Error('Camera video stream timeout'));
                    }, 5000);
                    
                    video.onloadedmetadata = () => {
                        clearTimeout(timeout);
                        canvas.width = video.videoWidth;
                        canvas.height = video.videoHeight;
                        console.log(`Camera ready: ${video.videoWidth}x${video.videoHeight}`);
                        resolve();
                    };
                    
                    video.onerror = (err) => {
                        clearTimeout(timeout);
                        reject(new Error('Video stream error: ' + err.message));
                    };
                });
                
                startBtn.disabled = true;
                stopBtn.disabled = false;
                cameraSelect.disabled = true;
                isStreaming = true;
                
                // Connect WebSocket
                connectWebSocket();
                
                // Start sending frames (30 FPS)
                frameInterval = setInterval(sendFrame, 1000 / 30);
                console.log('Frame sending started at 30 FPS');
                
            } catch (error) {
                console.error('Error accessing camera:', error);
                let errorMsg = 'Could not access selected camera.';
                
                if (error.name === 'NotAllowedError' || error.name === 'PermissionDeniedError') {
                    errorMsg = 'Camera permission denied. Please allow camera access in your browser settings and try again.';
                } else if (error.name === 'NotFoundError' || error.name === 'DevicesNotFoundError') {
                    errorMsg = 'Camera not found. Please select a different camera or check if the camera is connected.';
                } else if (error.name === 'NotReadableError' || error.name === 'TrackStartError') {
                    errorMsg = 'Camera is being used by another application. Please close other apps using the camera (Zoom, Teams, Skype, etc.)';
                } else if (error.message) {
                    errorMsg = error.message;
                }
                
                alert(errorMsg + '\\n\\nTroubleshooting:\\n1. Try selecting a different camera\\n2. Refresh the page and try again\\n3. Close other applications using the camera\\n4. Check browser camera permissions');
                
                // Reset UI
                startBtn.disabled = false;
                stopBtn.disabled = true;
                cameraSelect.disabled = false;
                isStreaming = false;
            }
        });
        
        // Stop camera
        stopBtn.addEventListener('click', () => {
            // Stop frame sending
            if (frameInterval) {
                clearInterval(frameInterval);
                frameInterval = null;
                console.log('Frame sending stopped');
            }
            
            // Stop camera stream
            if (stream) {
                stream.getTracks().forEach(track => track.stop());
                stream = null;
            }
            
            // Close WebSocket
            if (ws) {
                ws.close();
                ws = null;
            }
            
            startBtn.disabled = false;
            stopBtn.disabled = true;
            cameraSelect.disabled = false;
            isStreaming = false;
            
            status.textContent = 'Disconnected';
            status.className = 'status disconnected';
            
            // Clear canvas
            ctx.clearRect(0, 0, canvas.width, canvas.height);
        });
        
        // Connect WebSocket
        function connectWebSocket() {
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            const wsUrl = `${protocol}//${window.location.host}/ws`;
            
            ws = new WebSocket(wsUrl);
            
            ws.onopen = () => {
                status.textContent = 'Connected';
                status.className = 'status connected';
                console.log('WebSocket connected');
            };
            
            ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                updateStats(data);
                drawDetections(data.detections);
            };
            
            ws.onclose = () => {
                status.textContent = 'Disconnected';
                status.className = 'status disconnected';
                console.log('WebSocket disconnected');
            };
            
            ws.onerror = (error) => {
                console.error('WebSocket error:', error);
            };
        }
        
        // Send frame to server
        function sendFrame() {
            if (!isStreaming || !ws || ws.readyState !== WebSocket.OPEN) {
                return;
            }
            
            if (!video.videoWidth || !video.videoHeight) {
                console.warn('Video not ready yet');
                return;
            }
            
            try {
                // Draw current video frame to canvas
                ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
                
                // Convert to base64 JPEG
                const imageData = canvas.toDataURL('image/jpeg', 0.8);
                const base64Data = imageData.split(',')[1];
                
                if (!base64Data || base64Data.length < 100) {
                    console.error('Invalid frame data');
                    return;
                }
                
                // Send to server
                ws.send(JSON.stringify({
                    frame: base64Data  // ONLY frame key, removed type
                }));
                
            } catch (error) {
                console.error('Error sending frame:', error);
            }
        }
        
        // Update statistics
        function updateStats(data) {
            fpsElement.textContent = Math.round(data.fps || 0);
            latencyElement.textContent = Math.round((data.processing_time || 0) * 1000);
            detectionsCountElement.textContent = data.detections ? data.detections.length : 0;
            
            // Update detections list
            if (data.detections && data.detections.length > 0) {
                const detectionsHtml = data.detections.map(det => `
                    <div class="detection-item">
                        <div class="detection-class">${det.class_name}</div>
                        <div class="detection-confidence">Confidence: ${(det.confidence * 100).toFixed(1)}%</div>
                    </div>
                `).join('');
                
                detectionsList.innerHTML = detectionsHtml;
            }
        }
        
        // Draw detection boxes
        function drawDetections(detections) {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            
            if (!detections) return;
            
            detections.forEach(detection => {
                const [x1, y1, x2, y2] = detection.bbox;
                
                // Draw bounding box
                ctx.strokeStyle = '#007bff';
                ctx.lineWidth = 2;
                ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
                
                // Draw label background
                const label = `${detection.class_name} (${(detection.confidence * 100).toFixed(1)}%)`;
                ctx.font = '14px Arial';
                const textWidth = ctx.measureText(label).width;
                
                ctx.fillStyle = '#007bff';
                ctx.fillRect(x1, y1 - 20, textWidth + 10, 20);
                
                // Draw label text
                ctx.fillStyle = 'white';
                ctx.fillText(label, x1 + 5, y1 - 5);
            });
        }
    </script>
</body>
</html>
        """


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    ensure_directories()
    
    api = CardDetectionAPI()
    return api.app


# Create the app instance
app = create_app()


def main():
    """Main function to run the server."""
    logger.add("logs/api.log", rotation="10 MB")
    
    logger.info("Starting CardVision AI API server...")
    
    uvicorn.run(
        "backend.api:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        workers=settings.workers if not settings.reload else 1,
        log_level=settings.log_level.lower()
    )


if __name__ == "__main__":
    main()


