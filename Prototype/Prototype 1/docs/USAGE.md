# CardVision AI - Usage Guide

## Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd CardVision-AI

# Install dependencies
pip install -r requirements.txt
```

### 2. Prepare Dataset

```bash
# Run data preparation script
python scripts/prepare_data.py
```

This will:
- Validate the dataset structure
- Split data into train/val/test sets (70%/20%/10%)
- Create YOLO format annotations
- Generate dataset configuration file

### 3. Train Model

```bash
# Train the YOLOv8 model
python scripts/train_model.py
```

This will:
- Load YOLOv8 model
- Train on the prepared dataset
- Save trained model to `models/card_detection.pt`
- Export to ONNX format
- Generate training plots

### 4. Run Application

```bash
# Start the API server
python main.py
```

The application will be available at `http://localhost:8000`

## Detailed Usage

### Data Preparation

The `prepare_data.py` script handles all dataset preparation:

```bash
python scripts/prepare_data.py
```

**What it does:**
- Validates dataset structure
- Loads COCO annotations
- Creates train/validation/test splits
- Copies images and annotations to organized directories
- Validates YOLO format annotations
- Generates dataset statistics

**Output:**
```
data/
├── train/
│   ├── images/
│   └── labels/
├── val/
│   ├── images/
│   └── labels/
├── test/
│   ├── images/
│   └── labels/
└── dataset.yaml
```

### Model Training

The `train_model.py` script trains the YOLOv8 model:

```bash
python scripts/train_model.py
```

**Configuration:**
- Model size: YOLOv8n (nano) for speed
- Epochs: 100
- Batch size: 16
- Image size: 640x640
- Data augmentation: HSV, flip, mosaic, etc.

**Output:**
- Trained model: `models/card_detection.pt`
- ONNX export: `models/card_detection.onnx`
- Training plots: `training_results.png`
- Training logs: `logs/training.log`

### API Usage

#### Start Server

```bash
# Basic usage
python main.py

# Custom configuration
python main.py --host 0.0.0.0 --port 8000 --workers 1

# With auto-reload for development
python main.py --reload
```

#### Web Interface

Open `http://localhost:8000` in your browser to access the web interface.

**Features:**
- Live camera preview
- Real-time detection overlays
- Performance statistics (FPS, latency)
- Confidence threshold adjustment
- Detection history

#### API Endpoints

**Health Check:**
```bash
curl http://localhost:8000/health
```

**Predict Image:**
```bash
curl -X POST "http://localhost:8000/predict" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@card_image.jpg"
```

**Get Configuration:**
```bash
curl http://localhost:8000/config
```

**Update Configuration:**
```bash
curl -X POST "http://localhost:8000/config" \
     -H "Content-Type: application/json" \
     -d '{"confidence_threshold": 0.7}'
```

## Docker Deployment

### Build and Run

```bash
# Build Docker image
docker build -t cardvision-ai .

# Run container
docker run -p 8000:8000 cardvision-ai
```

### Docker Compose

```bash
# Start with docker-compose
docker-compose up --build

# Start with GPU support
docker-compose --profile gpu up --build
```

### Environment Variables

```bash
# Set environment variables
docker run -p 8000:8000 \
  -e MODEL_PATH=models/card_detection.pt \
  -e CONFIDENCE_THRESHOLD=0.5 \
  -e NMS_THRESHOLD=0.4 \
  cardvision-ai
```

## Configuration

### Settings File

Edit `config/settings.py` to modify default settings:

```python
class Settings(BaseSettings):
    # Model Configuration
    model_path: str = "models/card_detection.pt"
    confidence_threshold: float = 0.5
    nms_threshold: float = 0.4
    max_detections: int = 100
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 1
    
    # Camera Configuration
    camera_width: int = 640
    camera_height: int = 480
    camera_fps: int = 30
```

### Environment Variables

Create a `.env` file or set environment variables:

```bash
MODEL_PATH=models/card_detection.pt
CONFIDENCE_THRESHOLD=0.5
NMS_THRESHOLD=0.4
MAX_DETECTIONS=100
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO
```

## Testing

### Run Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_api.py -v

# Run with coverage
pytest tests/ --cov=backend --cov=config
```

### Test Coverage

The test suite covers:
- API endpoints
- WebSocket functionality
- Configuration management
- Data validation
- Model inference
- Error handling

## Performance Optimization

### Model Optimization

1. **Use smaller model**: YOLOv8n for speed, YOLOv8s/m for accuracy
2. **Reduce image size**: Lower resolution for faster inference
3. **Batch processing**: Process multiple images together
4. **GPU acceleration**: Use CUDA for faster inference

### Server Optimization

1. **Increase workers**: More worker processes for higher throughput
2. **Enable caching**: Cache model predictions
3. **Compression**: Compress responses
4. **Connection pooling**: Reuse connections

### Example Optimizations

```python
# Use GPU if available
device = "cuda" if torch.cuda.is_available() else "cpu"

# Reduce image size for faster processing
image = cv2.resize(image, (416, 416))

# Use smaller batch size for real-time processing
batch_size = 1
```

## Troubleshooting

### Common Issues

**1. Model not loading**
```bash
# Check if model file exists
ls -la models/card_detection.pt

# Check model path in settings
python -c "from config.settings import settings; print(settings.model_path)"
```

**2. Camera not working**
```bash
# Check camera permissions
# On Linux: add user to video group
sudo usermod -a -G video $USER

# Check camera device
ls /dev/video*
```

**3. Low performance**
```bash
# Check GPU availability
python -c "import torch; print(torch.cuda.is_available())"

# Monitor system resources
htop
nvidia-smi  # If using GPU
```

**4. WebSocket connection issues**
```bash
# Check firewall settings
# Ensure port 8000 is open
# Check browser console for errors
```

### Logs

Check logs for debugging:

```bash
# API logs
tail -f logs/api.log

# Training logs
tail -f logs/training.log

# Data preparation logs
tail -f logs/data_preparation.log
```

### Debug Mode

Enable debug mode for detailed logging:

```bash
python main.py --log-level DEBUG
```

## Advanced Usage

### Custom Model Training

1. **Modify training parameters** in `scripts/train_model.py`
2. **Adjust data augmentation** in the `augment_config`
3. **Change model architecture** by using different YOLOv8 sizes
4. **Add custom loss functions** or optimizers

### API Integration

**Python client example:**
```python
import requests
import cv2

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
detections = response.json()["detections"]
for detection in detections:
    print(f"Card: {detection['class_name']}, Confidence: {detection['confidence']}")
```

**JavaScript client example:**
```javascript
// WebSocket connection
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    data.detections.forEach(detection => {
        console.log(`Card: ${detection.class_name}, Confidence: ${detection.confidence}`);
    });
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

## Production Deployment

### Security Considerations

1. **Authentication**: Add API key authentication
2. **Rate limiting**: Implement request rate limiting
3. **CORS**: Configure CORS for specific domains
4. **HTTPS**: Use SSL/TLS encryption
5. **Input validation**: Validate all inputs

### Scaling

1. **Load balancing**: Use multiple server instances
2. **Database**: Add database for persistent storage
3. **Caching**: Implement Redis for caching
4. **Monitoring**: Add application monitoring
5. **Logging**: Centralized logging system

### Example Production Setup

```yaml
# docker-compose.prod.yml
version: '3.8'
services:
  cardvision-ai:
    build: .
    ports:
      - "8000:8000"
    environment:
      - MODEL_PATH=models/card_detection.pt
      - CONFIDENCE_THRESHOLD=0.5
      - LOG_LEVEL=INFO
    volumes:
      - ./models:/app/models
      - ./logs:/app/logs
    restart: unless-stopped
    deploy:
      replicas: 3
      resources:
        limits:
          memory: 4G
        reservations:
          memory: 2G

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - cardvision-ai
```

## Support

For issues and questions:
1. Check the logs for error messages
2. Review the API documentation
3. Run the test suite to verify functionality
4. Check the troubleshooting section
5. Create an issue with detailed information



