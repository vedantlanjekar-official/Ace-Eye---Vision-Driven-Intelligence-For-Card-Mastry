#!/usr/bin/env python3
"""
Optimized Real-Time Card Detection
High-speed inference with minimal latency for card detection
"""

import cv2
import numpy as np
import time
from pathlib import Path
from ultralytics import YOLO
import torch
from typing import List, Tuple, Dict
from loguru import logger

class OptimizedCardDetector:
    def __init__(self, model_path: str = "models/card_detection.pt"):
        self.model_path = model_path
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.confidence_threshold = 0.5
        self.nms_threshold = 0.4
        self.max_detections = 100
        
        # Performance tracking
        self.fps_counter = 0
        self.fps_start_time = time.time()
        self.current_fps = 0
        self.inference_times = []
        
    def load_model(self) -> bool:
        """Load the trained model with optimizations"""
        try:
            logger.info(f"📦 Loading optimized model from {self.model_path}")
            
            if not Path(self.model_path).exists():
                logger.error(f"❌ Model not found: {self.model_path}")
                return False
            
            # Load model
            self.model = YOLO(self.model_path)
            
            # Optimize for inference
            self.model.to(self.device)
            
            # Set model to evaluation mode
            self.model.model.eval()
            
            # Warm up the model
            logger.info("🔥 Warming up model...")
            dummy_input = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
            for _ in range(5):
                self.model.predict(dummy_input, verbose=False, conf=0.5)
            
            logger.info(f"✅ Model loaded successfully on {self.device}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to load model: {e}")
            return False
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for optimal inference"""
        # Resize to model input size (640x640)
        if image.shape[:2] != (640, 640):
            image = cv2.resize(image, (640, 640))
        
        # Convert BGR to RGB if needed
        if len(image.shape) == 3 and image.shape[2] == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        return image
    
    def detect_cards(self, image: np.ndarray) -> Tuple[List[Dict], float]:
        """Detect cards in image with optimized inference"""
        if self.model is None:
            return [], 0.0
        
        # Preprocess image
        processed_image = self.preprocess_image(image)
        
        # Run inference
        start_time = time.time()
        results = self.model.predict(
            processed_image,
            conf=self.confidence_threshold,
            iou=self.nms_threshold,
            max_det=self.max_detections,
            verbose=False,
            half=True if self.device == "cuda" else False,  # Use FP16 on GPU
            agnostic_nms=False
        )
        inference_time = time.time() - start_time
        
        # Track inference time
        self.inference_times.append(inference_time)
        if len(self.inference_times) > 30:  # Keep last 30 measurements
            self.inference_times.pop(0)
        
        # Process results
        detections = []
        if results and len(results) > 0:
            result = results[0]
            if result.boxes is not None:
                boxes = result.boxes.xyxy.cpu().numpy()  # x1, y1, x2, y2
                confidences = result.boxes.conf.cpu().numpy()
                class_ids = result.boxes.cls.cpu().numpy().astype(int)
                
                for i in range(len(boxes)):
                    detection = {
                        'bbox': boxes[i].tolist(),
                        'confidence': float(confidences[i]),
                        'class_id': int(class_ids[i]),
                        'class_name': self.get_class_name(class_ids[i])
                    }
                    detections.append(detection)
        
        return detections, inference_time
    
    def get_class_name(self, class_id: int) -> str:
        """Get class name from class ID"""
        # Card class names (53 total: 52 cards + joker)
        card_names = [
            # Hearts
            "AH", "2H", "3H", "4H", "5H", "6H", "7H", "8H", "9H", "TH", "JH", "QH", "KH",
            # Diamonds  
            "AD", "2D", "3D", "4D", "5D", "6D", "7D", "8D", "9D", "TD", "JD", "QD", "KD",
            # Clubs
            "AC", "2C", "3C", "4C", "5C", "6C", "7C", "8C", "9C", "TC", "JC", "QC", "KC",
            # Spades
            "AS", "2S", "3S", "4S", "5S", "6S", "7S", "8S", "9S", "TS", "JS", "QS", "KS",
            # Jokers
            "JOKER"
        ]
        
        if 0 <= class_id < len(card_names):
            return card_names[class_id]
        return f"Unknown_{class_id}"
    
    def update_fps(self):
        """Update FPS counter"""
        self.fps_counter += 1
        current_time = time.time()
        
        if current_time - self.fps_start_time >= 1.0:  # Update every second
            self.current_fps = self.fps_counter / (current_time - self.fps_start_time)
            self.fps_counter = 0
            self.fps_start_time = current_time
    
    def get_performance_stats(self) -> Dict:
        """Get current performance statistics"""
        avg_inference_time = np.mean(self.inference_times) if self.inference_times else 0
        min_inference_time = np.min(self.inference_times) if self.inference_times else 0
        max_inference_time = np.max(self.inference_times) if self.inference_times else 0
        
        return {
            'fps': self.current_fps,
            'avg_inference_time_ms': avg_inference_time * 1000,
            'min_inference_time_ms': min_inference_time * 1000,
            'max_inference_time_ms': max_inference_time * 1000,
            'device': self.device,
            'confidence_threshold': self.confidence_threshold,
            'nms_threshold': self.nms_threshold
        }
    
    def set_confidence_threshold(self, threshold: float):
        """Set confidence threshold for detection"""
        self.confidence_threshold = max(0.1, min(0.9, threshold))
        logger.info(f"🎯 Confidence threshold set to {self.confidence_threshold}")
    
    def set_nms_threshold(self, threshold: float):
        """Set NMS threshold for detection"""
        self.nms_threshold = max(0.1, min(0.9, threshold))
        logger.info(f"🎯 NMS threshold set to {self.nms_threshold}")

def test_detector():
    """Test the optimized detector"""
    logger.info("🧪 Testing Optimized Card Detector")
    logger.info("=" * 50)
    
    detector = OptimizedCardDetector()
    
    # Load model
    if not detector.load_model():
        logger.error("❌ Failed to load model")
        return
    
    # Test with webcam
    logger.info("📹 Testing with webcam...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        logger.error("❌ Could not open webcam")
        return
    
    logger.info("🎥 Webcam opened. Press 'q' to quit, 'c' to change confidence threshold")
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Detect cards
            detections, inference_time = detector.detect_cards(frame)
            
            # Update FPS
            detector.update_fps()
            
            # Draw detections
            for detection in detections:
                bbox = detection['bbox']
                confidence = detection['confidence']
                class_name = detection['class_name']
                
                # Draw bounding box
                x1, y1, x2, y2 = map(int, bbox)
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                # Draw label
                label = f"{class_name}: {confidence:.2f}"
                cv2.putText(frame, label, (x1, y1 - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Draw performance info
            stats = detector.get_performance_stats()
            info_text = [
                f"FPS: {stats['fps']:.1f}",
                f"Inference: {stats['avg_inference_time_ms']:.1f}ms",
                f"Device: {stats['device']}",
                f"Detections: {len(detections)}"
            ]
            
            y_offset = 30
            for text in info_text:
                cv2.putText(frame, text, (10, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                y_offset += 25
            
            # Show frame
            cv2.imshow('Optimized Card Detection', frame)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('c'):
                # Change confidence threshold
                new_conf = float(input("Enter new confidence threshold (0.1-0.9): "))
                detector.set_confidence_threshold(new_conf)
    
    except KeyboardInterrupt:
        logger.info("⏹️  Testing interrupted by user")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        
        # Print final stats
        stats = detector.get_performance_stats()
        logger.info("📊 Final Performance Stats:")
        logger.info(f"   Average FPS: {stats['fps']:.1f}")
        logger.info(f"   Average Inference Time: {stats['avg_inference_time_ms']:.1f}ms")
        logger.info(f"   Min Inference Time: {stats['min_inference_time_ms']:.1f}ms")
        logger.info(f"   Max Inference Time: {stats['max_inference_time_ms']:.1f}ms")
        logger.info(f"   Device: {stats['device']}")

if __name__ == "__main__":
    test_detector()


