"""
Complete Setup and Run Script for CardVision AI
This script will install everything and run the application
"""

import subprocess
import sys
import os
from pathlib import Path

# Python executable path
PYTHON_EXE = r"C:\Users\vedan\AppData\Local\Programs\Python\Python314\python.exe"

def run_command(cmd, description):
    """Run a command and show progress"""
    print(f"\n{'='*70}")
    print(f"{description}")
    print(f"{'='*70}")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=False, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    print("="*70)
    print("       CardVision AI - Complete Setup and Run")
    print("="*70)
    print(f"\nPython: {PYTHON_EXE}")
    print(f"Project: {os.getcwd()}\n")
    
    # Step 1: Upgrade pip
    run_command(
        f'"{PYTHON_EXE}" -m pip install --upgrade pip',
        "Step 1: Upgrading pip"
    )
    
    # Step 2: Install core packages
    packages = [
        "torch torchvision --index-url https://download.pytorch.org/whl/cpu",
        "ultralytics",
        "opencv-python",
        "fastapi uvicorn[standard]",
        "websockets python-multipart",
        "pydantic pydantic-settings",
        "loguru pyyaml",
        "pandas scikit-learn",
        "matplotlib seaborn"
    ]
    
    for pkg in packages:
        run_command(
            f'"{PYTHON_EXE}" -m pip install {pkg}',
            f"Installing {pkg.split()[0]}"
        )
    
    # Step 3: Create directories
    print("\n" + "="*70)
    print("Creating directories...")
    print("="*70)
    dirs = [
        "models", "logs",
        "data/train/images", "data/train/labels",
        "data/val/images", "data/val/labels",
        "data/test/images", "data/test/labels"
    ]
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)
    print("✓ Directories created")
    
    # Step 4: Prepare data
    print("\n" + "="*70)
    print("Preparing dataset...")
    print("="*70)
    run_command(
        f'"{PYTHON_EXE}" scripts\\prepare_data.py',
        "Data preparation"
    )
    
    # Step 5: Download pretrained model (skip training for now)
    print("\n" + "="*70)
    print("Downloading pretrained YOLOv8 model...")
    print("="*70)
    run_command(
        f'"{PYTHON_EXE}" -c "from ultralytics import YOLO; model = YOLO(\'yolov8n.pt\'); print(\'Model downloaded!\')"',
        "Model download"
    )
    
    # Step 6: Run the application
    print("\n" + "="*70)
    print("Starting CardVision AI Application...")
    print("="*70)
    print("\nOnce running, open your browser to: http://localhost:8000")
    print("Press Ctrl+C to stop the server\n")
    
    try:
        subprocess.run([PYTHON_EXE, "main.py"], check=True)
    except KeyboardInterrupt:
        print("\n\nServer stopped by user")
    except Exception as e:
        print(f"\n\nError running server: {e}")

if __name__ == "__main__":
    main()



