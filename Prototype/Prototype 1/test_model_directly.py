#!/usr/bin/env python3
"""
Direct Model Test - Verify the model works
"""

from ultralytics import YOLO
from pathlib import Path
import cv2
import numpy as np
from loguru import logger

def test_model():
    """Test the trained model directly"""
    logger.info("🧪 Testing Trained Model Directly")
    logger.info("=" * 60)
    
    # Check model exists
    model_path = "models/card_detection.pt"
    if not Path(model_path).exists():
        logger.error(f"❌ Model not found: {model_path}")
        return False
    
    logger.info(f"📦 Loading model: {model_path}")
    model = YOLO(model_path)
    
    # Test with a real card image from dataset
    test_image_dir = Path("data/cards/test/images")
    if test_image_dir.exists():
        test_images = list(test_image_dir.glob("*.jpg"))[:5]  # Test first 5 images
        
        if test_images:
            logger.info(f"🎯 Testing with {len(test_images)} images from test set")
            
            for img_path in test_images:
                logger.info(f"\n📷 Testing: {img_path.name}")
                
                # Load image
                image = cv2.imread(str(img_path))
                
                # Run prediction
                results = model.predict(
                    image,
                    conf=0.25,  # Lower confidence to see all detections
                    iou=0.4,
                    verbose=True
                )
                
                # Print results
                if results and len(results) > 0:
                    result = results[0]
                    if result.boxes is not None and len(result.boxes) > 0:
                        logger.info(f"✅ Detections: {len(result.boxes)}")
                        for box in result.boxes:
                            conf = float(box.conf[0])
                            cls = int(box.cls[0])
                            logger.info(f"   → Class {cls}, Confidence: {conf:.2f}")
                    else:
                        logger.warning("⚠️  No boxes detected")
                else:
                    logger.warning("⚠️  No results returned")
        else:
            logger.warning("No test images found")
    else:
        logger.warning(f"Test directory not found: {test_image_dir}")
    
    # Test with webcam
    logger.info("\n📹 Testing with webcam...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        logger.error("❌ Could not open webcam")
        return False
    
    logger.info("✅ Webcam opened")
    logger.info("📸 Capturing 5 frames and running detection...")
    
    for i in range(5):
        ret, frame = cap.read()
        if ret:
            logger.info(f"\nFrame {i+1}:")
            logger.info(f"  Size: {frame.shape}")
            
            # Run prediction
            results = model.predict(
                frame,
                conf=0.25,
                iou=0.4,
                verbose=False
            )
            
            if results and len(results) > 0:
                result = results[0]
                if result.boxes is not None:
                    logger.info(f"  Detections: {len(result.boxes)}")
                    for box in result.boxes:
                        conf = float(box.conf[0])
                        cls = int(box.cls[0])
                        logger.info(f"    → Class {cls}, Conf: {conf:.2f}")
                else:
                    logger.info("  No detections")
            
            import time
            time.sleep(0.5)
    
    cap.release()
    logger.info("\n✅ Model test complete!")
    return True

if __name__ == "__main__":
    test_model()


