# Getting Started with CardVision AI

Welcome to CardVision AI! This guide will help you get started with the real-time playing card detection system.

## Prerequisites

Before you begin, ensure you have the following installed:

- Python 3.8 or higher
- pip (Python package manager)
- Git (for version control)
- Webcam or camera device (for real-time detection)
- (Optional) CUDA-compatible GPU for faster inference

## Installation Steps

### Step 1: Clone or Extract the Repository

If you received the project as a zip file, extract it to your desired location.

```bash
cd AceEye
```

### Step 2: Run Setup Script

The easiest way to get started is to run the setup script:

```bash
python setup.py
```

This will:
- Check Python version
- Create necessary directories
- Set up environment variables
- Install all dependencies
- Validate dataset structure

### Step 3: Manual Setup (Alternative)

If you prefer manual setup:

```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create necessary directories
python -c "from config.settings import ensure_directories; ensure_directories()"
```

## Dataset Preparation

Your dataset is already in the `Datasets` directory. Now prepare it for training:

```bash
python scripts/prepare_data.py
```

**What this does:**
- Validates dataset structure (2,757 images)
- Creates train/validation/test splits (70%/20%/10%)
- Organizes images and annotations
- Generates YOLO configuration file

**Expected output:**
```
✓ Found 2757 images and 2757 annotations
✓ Dataset split: 1929 train, 551 val, 277 test
✓ Dataset preparation completed successfully!
```

**Output structure:**
```
data/
├── train/
│   ├── images/     # 1,929 images
│   └── labels/     # 1,929 YOLO annotations
├── val/
│   ├── images/     # 551 images
│   └── labels/     # 551 YOLO annotations
├── test/
│   ├── images/     # 277 images
│   └── labels/     # 277 YOLO annotations
└── dataset.yaml    # YOLO dataset configuration
```

## Model Training

Now train the YOLOv8 model on your prepared dataset:

```bash
python scripts/train_model.py
```

**Training configuration:**
- Model: YOLOv8n (nano - optimized for speed)
- Epochs: 100
- Batch size: 16
- Image size: 640x640
- Data augmentation: Enabled

**Expected training time:**
- CPU: ~4-6 hours
- GPU (CUDA): ~30-60 minutes

**What this produces:**
- `models/card_detection.pt` - Trained PyTorch model
- `models/card_detection.onnx` - ONNX export for deployment
- `training_results.png` - Training metrics visualization
- `runs/train/card_detection/` - Full training logs and checkpoints

**Training output:**
```
✓ Model loaded: YOLOv8n
✓ Training on 1929 images
✓ Validating on 551 images
✓ Best mAP@0.5: 0.95+ (expected)
✓ Model saved to models/card_detection.pt
```

## Running the Application

### Option 1: Quick Start (Recommended)

```bash
python main.py
```

Then open your browser and navigate to:
```
http://localhost:8000
```

### Option 2: With Custom Configuration

```bash
python main.py --host 0.0.0.0 --port 8000 --workers 1 --log-level INFO
```

### Option 3: Development Mode (Auto-reload)

```bash
python main.py --reload
```

### Option 4: Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or with GPU support
docker-compose --profile gpu up --build
```

## Using the Web Interface

Once the application is running, the web interface provides:

### 1. Camera Controls
- **Start Camera**: Activates your webcam
- **Stop Camera**: Deactivates the camera
- **Confidence Threshold**: Adjust detection sensitivity (0.1-1.0)

### 2. Live Detection
- Real-time bounding boxes around detected cards
- Card labels (e.g., "AS", "KH", "10D")
- Confidence scores for each detection

### 3. Performance Statistics
- **FPS**: Frames processed per second
- **Latency**: Processing time per frame (milliseconds)
- **Detections**: Number of cards detected in current frame

### 4. Detection History
- List of recently detected cards
- Confidence scores for each detection

## Testing the API

### Using cURL

**Health Check:**
```bash
curl http://localhost:8000/health
```

**Predict from Image:**
```bash
curl -X POST "http://localhost:8000/predict" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@path/to/your/card_image.jpg"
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

### Using Python

```python
import requests

# Health check
response = requests.get("http://localhost:8000/health")
print(response.json())

# Predict image
with open("card_image.jpg", "rb") as f:
    files = {"file": f}
    response = requests.post("http://localhost:8000/predict", files=files)
    print(response.json())
```

### Using JavaScript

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
```

## Running Tests

Verify everything is working correctly:

```bash
# Install test dependencies (if not already installed)
pip install pytest pytest-asyncio httpx

# Run all tests
pytest tests/ -v

# Run with detailed output
pytest tests/ -v -s

# Run with coverage report
pytest tests/ --cov=backend --cov=config --cov-report=html
```

## Common Issues and Solutions

### Issue 1: Model Not Found
**Error:** `Model file not found at models/card_detection.pt`

**Solution:**
```bash
# Train the model first
python scripts/train_model.py

# Or download a pre-trained model (if available)
# and place it in the models/ directory
```

### Issue 2: Camera Not Working
**Error:** Camera permission denied or not accessible

**Solution:**
- Check browser permissions for camera access
- Ensure no other application is using the camera
- Try a different browser (Chrome/Firefox recommended)
- On Linux: Add user to video group: `sudo usermod -a -G video $USER`

### Issue 3: Import Errors
**Error:** `ModuleNotFoundError: No module named 'X'`

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade

# Or install specific missing module
pip install <module_name>
```

### Issue 4: Port Already in Use
**Error:** `Address already in use`

**Solution:**
```bash
# Find process using port 8000
# Windows:
netstat -ano | findstr :8000

# Linux/Mac:
lsof -i :8000

# Kill the process or use a different port
python main.py --port 8001
```

### Issue 5: Low FPS/Performance
**Problem:** Slow detection, low FPS

**Solution:**
- Reduce image resolution in camera settings
- Close other applications
- Use GPU if available
- Reduce confidence threshold
- Use a smaller model or optimize settings

## Next Steps

Now that you have CardVision AI running, you can:

1. **Test Different Cards**: Try various playing cards and orientations
2. **Adjust Settings**: Fine-tune confidence thresholds for your use case
3. **Integrate API**: Build applications using the REST API
4. **Deploy to Cloud**: Use Docker to deploy on AWS, GCP, or Azure
5. **Customize Model**: Retrain with additional data or different parameters
6. **Extend Functionality**: Add card counting, hand evaluation, etc.

## Documentation

For more detailed information, check out:

- **API Documentation**: `docs/API.md`
- **Usage Guide**: `docs/USAGE.md`
- **Deployment Guide**: `docs/DEPLOYMENT.md`
- **Project Summary**: `PROJECT_SUMMARY.md`

## Support

If you encounter issues:

1. Check the logs in `logs/` directory
2. Review the troubleshooting section above
3. Ensure all dependencies are installed correctly
4. Verify dataset structure is correct
5. Check that the model is properly trained

## Performance Expectations

With the default configuration, you should expect:

- **Accuracy**: >95% mAP on test set
- **Speed**: 30-60 FPS on modern CPUs, 100+ FPS with GPU
- **Latency**: <50ms end-to-end processing
- **Memory**: ~2-4GB RAM usage

## Tips for Best Results

1. **Good Lighting**: Ensure adequate lighting for card detection
2. **Steady Camera**: Minimize camera shake for better accuracy
3. **Card Visibility**: Keep cards flat and fully visible
4. **Background**: Use contrasting backgrounds for better detection
5. **Distance**: Keep cards at appropriate distance from camera

## Congratulations! 🎉

You've successfully set up CardVision AI! The system is now ready to detect playing cards in real-time from your camera feed.

Enjoy using CardVision AI for your playing card detection needs!


