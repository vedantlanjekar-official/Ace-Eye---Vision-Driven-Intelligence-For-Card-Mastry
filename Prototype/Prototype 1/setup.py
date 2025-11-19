#!/usr/bin/env python3
"""
Setup script for CardVision AI.
"""

import os
import sys
import subprocess
from pathlib import Path


def run_command(command: str, description: str):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False


def check_python_version():
    """Check Python version."""
    print("🐍 Checking Python version...")
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True


def install_dependencies():
    """Install Python dependencies."""
    print("📦 Installing dependencies...")
    
    # Check if requirements.txt exists
    if not Path("requirements.txt").exists():
        print("❌ requirements.txt not found")
        return False
        
    # Install dependencies
    return run_command("pip install -r requirements.txt", "Installing Python dependencies")


def create_directories():
    """Create necessary directories."""
    print("📁 Creating directories...")
    
    directories = [
        "models",
        "logs", 
        "data/train",
        "data/val",
        "data/test",
        "frontend/static",
        "frontend/templates",
        "tests",
        "docs",
        "utils"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        
    print("✅ Directories created successfully")
    return True


def setup_environment():
    """Setup environment variables."""
    print("🔧 Setting up environment...")
    
    env_content = """# CardVision AI Environment Variables

# Model Configuration
MODEL_PATH=models/card_detection.pt
CONFIDENCE_THRESHOLD=0.5
NMS_THRESHOLD=0.4
MAX_DETECTIONS=100

# Server Configuration
HOST=0.0.0.0
PORT=8000
WORKERS=1

# Camera Configuration
CAMERA_WIDTH=640
CAMERA_HEIGHT=480
CAMERA_FPS=30

# Dataset Configuration
DATASET_PATH=Datasets
TRAIN_SPLIT=0.7
VAL_SPLIT=0.2
TEST_SPLIT=0.1

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=logs/cardvision.log

# Development Configuration
DEBUG=false
RELOAD=false
"""
    
    with open(".env", "w") as f:
        f.write(env_content)
        
    print("✅ Environment file created")
    return True


def check_dataset():
    """Check if dataset is available."""
    print("📊 Checking dataset...")
    
    dataset_path = Path("Datasets")
    if not dataset_path.exists():
        print("⚠️  Dataset directory not found")
        print("   Please ensure the dataset is in the 'Datasets' directory")
        return False
        
    # Check for required subdirectories
    required_dirs = [
        "Datasets/Images/Images",
        "Datasets/YOLO_Annotations/YOLO_Annotations",
        "Datasets/annotation.json"
    ]
    
    missing_dirs = []
    for dir_path in required_dirs:
        if not Path(dir_path).exists():
            missing_dirs.append(dir_path)
            
    if missing_dirs:
        print("⚠️  Missing dataset components:")
        for dir_path in missing_dirs:
            print(f"   - {dir_path}")
        return False
        
    print("✅ Dataset structure looks good")
    return True


def run_tests():
    """Run basic tests."""
    print("🧪 Running tests...")
    
    # Check if pytest is available
    try:
        import pytest
    except ImportError:
        print("⚠️  pytest not installed, skipping tests")
        return True
        
    # Run tests
    return run_command("python -m pytest tests/ -v", "Running tests")


def main():
    """Main setup function."""
    print("🚀 CardVision AI Setup")
    print("=" * 50)
    
    success = True
    
    # Check Python version
    if not check_python_version():
        success = False
        
    # Create directories
    if not create_directories():
        success = False
        
    # Setup environment
    if not setup_environment():
        success = False
        
    # Install dependencies
    if not install_dependencies():
        success = False
        
    # Check dataset
    if not check_dataset():
        print("⚠️  Dataset check failed, but setup can continue")
        
    # Run tests
    if not run_tests():
        print("⚠️  Tests failed, but setup can continue")
        
    print("\n" + "=" * 50)
    if success:
        print("🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Prepare dataset: python scripts/prepare_data.py")
        print("2. Train model: python scripts/train_model.py")
        print("3. Start application: python main.py")
        print("4. Open browser: http://localhost:8000")
    else:
        print("❌ Setup completed with errors")
        print("Please check the error messages above and fix any issues")
        
    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)



