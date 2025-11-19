"""
API Documentation for CardVision AI
"""

# CardVision AI API Documentation

## Overview

CardVision AI provides a RESTful API and WebSocket interface for real-time playing card detection. The API is built with FastAPI and provides endpoints for image prediction, configuration management, and real-time video streaming.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, no authentication is required. All endpoints are publicly accessible.

## Endpoints

### Health Check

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

### Get Configuration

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

### Update Configuration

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

### Predict Image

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

### Predict Base64 Image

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

### Get Statistics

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

## WebSocket API

### Real-time Video Streaming

**WebSocket** `/ws`

Establish a WebSocket connection for real-time video streaming.

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws');
```

**Send Frame:**
```javascript
ws.send(JSON.stringify({
  type: 'frame',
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

## Data Models

### DetectionResult

```json
{
  "class_id": 0,
  "class_name": "AS",
  "confidence": 0.95,
  "bbox": [100.0, 100.0, 200.0, 200.0]
}
```

**Fields:**
- `class_id`: Integer ID of the detected card class
- `class_name`: String name of the detected card (e.g., "AS", "KH", "JOKER")
- `confidence`: Float confidence score (0.0 to 1.0)
- `bbox`: Array of bounding box coordinates [x1, y1, x2, y2]

### Card Classes

The model can detect 53 different card classes:

**Standard Cards (52):**
- Ace: AS, AC, AD, AH
- Number cards (2-10): 2S, 2C, 2D, 2H, ..., 10S, 10C, 10D, 10H
- Face cards: JS, JC, JD, JH, QS, QC, QD, QH, KS, KC, KD, KH

**Special Cards:**
- JOKER

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request format"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Prediction failed"
}
```

### 503 Service Unavailable
```json
{
  "detail": "Model not loaded"
}
```

## Usage Examples

### Python Client

```python
import requests
import base64

# Health check
response = requests.get("http://localhost:8000/health")
print(response.json())

# Predict image
with open("card_image.jpg", "rb") as f:
    files = {"file": ("card_image.jpg", f, "image/jpeg")}
    response = requests.post("http://localhost:8000/predict", files=files)
    print(response.json())

# Predict base64 image
with open("card_image.jpg", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()
    data = {"image": image_data}
    response = requests.post("http://localhost:8000/predict_base64", json=data)
    print(response.json())
```

### JavaScript Client

```javascript
// Predict image
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:8000/predict', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data));

// WebSocket streaming
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onopen = () => {
  console.log('Connected to WebSocket');
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Detections:', data.detections);
};

// Send frame
const canvas = document.getElementById('canvas');
const imageData = canvas.toDataURL('image/jpeg', 0.8);
const base64Data = imageData.split(',')[1];

ws.send(JSON.stringify({
  type: 'frame',
  frame: base64Data
}));
```

## Performance Considerations

- **Inference Speed**: Typically 30-60 FPS depending on hardware
- **Latency**: <50ms end-to-end processing time
- **Memory Usage**: ~2-4GB RAM depending on model size
- **GPU Support**: Optional CUDA acceleration for faster inference

## Rate Limiting

Currently, no rate limiting is implemented. Consider implementing rate limiting for production deployments.

## CORS

CORS is enabled for all origins (`*`). Configure appropriately for production deployments.



