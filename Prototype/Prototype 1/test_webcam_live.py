#!/usr/bin/env python3
"""
Live Webcam Test with Visualization
Shows what the model sees and detects
"""

from ultralytics import YOLO
import cv2
from loguru import logger

def main():
    """Test with live webcam and show detections"""
    logger.info("🎥 Live Webcam Card Detection Test")
    logger.info("=" * 60)
    
    # Load model
    model = YOLO("models/card_detection.pt")
    logger.info("✅ Model loaded")
    
    # Open webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        logger.error("❌ Could not open webcam")
        return
    
    logger.info("✅ Webcam opened")
    logger.info("📹 Press 'q' to quit, 'c' to change confidence threshold")
    logger.info("🃏 Show playing cards to the camera!")
    
    confidence = 0.25  # Start with low threshold
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Run detection with current confidence
        results = model.predict(
            frame,
            conf=confidence,
            iou=0.4,
            verbose=False
        )
        
        # Draw detections
        if results and len(results) > 0:
            result = results[0]
            if result.boxes is not None:
                for box in result.boxes:
                    # Get box coordinates
                    x1, y1, x2, y2 = map(int, box.xyxy[0].cpu().numpy())
                    conf = float(box.conf[0].cpu().numpy())
                    cls = int(box.cls[0].cpu().numpy())
                    
                    # Card classes
                    card_names = [
                        "AH", "2H", "3H", "4H", "5H", "6H", "7H", "8H", "9H", "TH", "JH", "QH", "KH",
                        "AD", "2D", "3D", "4D", "5D", "6D", "7D", "8D", "9D", "TD", "JD", "QD", "KD",
                        "AC", "2C", "3C", "4C", "5C", "6C", "7C", "8C", "9C", "TC", "JC", "QC", "KC",
                        "AS", "2S", "3S", "4S", "5S", "6S", "7S", "8S", "9S", "TS", "JS", "QS", "KS",
                        "JOKER"
                    ]
                    
                    class_name = card_names[cls] if cls < len(card_names) else f"Class_{cls}"
                    
                    # Draw bounding box
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    
                    # Draw label
                    label = f"{class_name}: {conf:.2f}"
                    cv2.putText(frame, label, (x1, y1 - 10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Add info text
        cv2.putText(frame, f"Confidence: {confidence:.2f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, "Press 'q' to quit, 'c' to change conf", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Show frame
        cv2.imshow('CardVision AI - Live Test', frame)
        
        # Handle keyboard
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('c'):
            # Cycle through confidence thresholds
            if confidence == 0.25:
                confidence = 0.1
                logger.info("Confidence: 0.1 (very low - show everything)")
            elif confidence == 0.1:
                confidence = 0.5
                logger.info("Confidence: 0.5 (medium)")
            else:
                confidence = 0.25
                logger.info("Confidence: 0.25 (low-medium)")
    
    cap.release()
    cv2.destroyAllWindows()
    logger.info("✅ Test complete!")

if __name__ == "__main__":
    main()


