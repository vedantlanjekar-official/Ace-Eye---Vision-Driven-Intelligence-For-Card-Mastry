"""
Utility functions for CardVision AI.
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional
import base64
from pathlib import Path


def resize_image(image: np.ndarray, target_size: Tuple[int, int] = (640, 640)) -> np.ndarray:
    """
    Resize image while maintaining aspect ratio.
    
    Args:
        image: Input image
        target_size: Target size (width, height)
        
    Returns:
        Resized image
    """
    h, w = image.shape[:2]
    target_w, target_h = target_size
    
    # Calculate scaling factor
    scale = min(target_w / w, target_h / h)
    
    # Calculate new dimensions
    new_w = int(w * scale)
    new_h = int(h * scale)
    
    # Resize image
    resized = cv2.resize(image, (new_w, new_h))
    
    # Create padded image
    padded = np.zeros((target_h, target_w, 3), dtype=np.uint8)
    
    # Calculate padding
    pad_x = (target_w - new_w) // 2
    pad_y = (target_h - new_h) // 2
    
    # Place resized image in center
    padded[pad_y:pad_y + new_h, pad_x:pad_x + new_w] = resized
    
    return padded


def draw_detections(image: np.ndarray, detections: List[dict], 
                   class_names: List[str], confidence_threshold: float = 0.5) -> np.ndarray:
    """
    Draw detection boxes and labels on image.
    
    Args:
        image: Input image
        detections: List of detection dictionaries
        class_names: List of class names
        confidence_threshold: Minimum confidence threshold
        
    Returns:
        Image with drawn detections
    """
    result_image = image.copy()
    
    for detection in detections:
        if detection['confidence'] < confidence_threshold:
            continue
            
        # Extract detection data
        class_id = detection['class_id']
        confidence = detection['confidence']
        bbox = detection['bbox']
        
        # Get class name
        class_name = class_names[class_id] if class_id < len(class_names) else f"Class_{class_id}"
        
        # Draw bounding box
        x1, y1, x2, y2 = map(int, bbox)
        cv2.rectangle(result_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
        
        # Draw label background
        label = f"{class_name}: {confidence:.2f}"
        (text_width, text_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
        cv2.rectangle(result_image, (x1, y1 - text_height - 10), (x1 + text_width, y1), (0, 255, 0), -1)
        
        # Draw label text
        cv2.putText(result_image, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
        
    return result_image


def image_to_base64(image: np.ndarray, format: str = 'JPEG') -> str:
    """
    Convert image to base64 string.
    
    Args:
        image: Input image
        format: Image format ('JPEG', 'PNG')
        
    Returns:
        Base64 encoded image string
    """
    if format.upper() == 'JPEG':
        _, buffer = cv2.imencode('.jpg', image)
    elif format.upper() == 'PNG':
        _, buffer = cv2.imencode('.png', image)
    else:
        raise ValueError(f"Unsupported format: {format}")
        
    return base64.b64encode(buffer).decode('utf-8')


def base64_to_image(base64_string: str) -> np.ndarray:
    """
    Convert base64 string to image.
    
    Args:
        base64_string: Base64 encoded image string
        
    Returns:
        Decoded image
    """
    image_data = base64.b64decode(base64_string)
    nparr = np.frombuffer(image_data, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if image is None:
        raise ValueError("Could not decode base64 image")
        
    return image


def calculate_iou(box1: List[float], box2: List[float]) -> float:
    """
    Calculate Intersection over Union (IoU) of two bounding boxes.
    
    Args:
        box1: First bounding box [x1, y1, x2, y2]
        box2: Second bounding box [x1, y1, x2, y2]
        
    Returns:
        IoU value
    """
    # Calculate intersection area
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])
    
    if x2 <= x1 or y2 <= y1:
        return 0.0
        
    intersection = (x2 - x1) * (y2 - y1)
    
    # Calculate union area
    area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
    area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
    union = area1 + area2 - intersection
    
    return intersection / union if union > 0 else 0.0


def non_max_suppression(detections: List[dict], iou_threshold: float = 0.5) -> List[dict]:
    """
    Apply Non-Maximum Suppression to detections.
    
    Args:
        detections: List of detection dictionaries
        iou_threshold: IoU threshold for suppression
        
    Returns:
        Filtered detections
    """
    if not detections:
        return []
        
    # Sort detections by confidence
    sorted_detections = sorted(detections, key=lambda x: x['confidence'], reverse=True)
    
    filtered_detections = []
    
    for detection in sorted_detections:
        # Check if this detection overlaps with any already selected detection
        should_keep = True
        
        for kept_detection in filtered_detections:
            if detection['class_id'] == kept_detection['class_id']:
                iou = calculate_iou(detection['bbox'], kept_detection['bbox'])
                if iou > iou_threshold:
                    should_keep = False
                    break
                    
        if should_keep:
            filtered_detections.append(detection)
            
    return filtered_detections


def create_video_writer(output_path: str, fps: int = 30, 
                      frame_size: Tuple[int, int] = (640, 480)) -> cv2.VideoWriter:
    """
    Create video writer for saving video.
    
    Args:
        output_path: Output video file path
        fps: Frames per second
        frame_size: Frame size (width, height)
        
    Returns:
        VideoWriter object
    """
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(output_path, fourcc, fps, frame_size)
    
    if not writer.isOpened():
        raise ValueError(f"Could not create video writer for {output_path}")
        
    return writer


def get_camera_info() -> List[dict]:
    """
    Get information about available cameras.
    
    Returns:
        List of camera information dictionaries
    """
    cameras = []
    
    # Check first 10 camera indices
    for i in range(10):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                height, width = frame.shape[:2]
                cameras.append({
                    'index': i,
                    'width': width,
                    'height': height,
                    'available': True
                })
            cap.release()
        else:
            cameras.append({
                'index': i,
                'width': 0,
                'height': 0,
                'available': False
            })
            
    return cameras


def validate_image_file(file_path: str) -> bool:
    """
    Validate if file is a valid image.
    
    Args:
        file_path: Path to image file
        
    Returns:
        True if valid image, False otherwise
    """
    try:
        image = cv2.imread(file_path)
        return image is not None
    except Exception:
        return False


def get_image_info(image_path: str) -> dict:
    """
    Get information about an image file.
    
    Args:
        image_path: Path to image file
        
    Returns:
        Dictionary with image information
    """
    try:
        image = cv2.imread(image_path)
        if image is None:
            return {'valid': False, 'error': 'Could not load image'}
            
        height, width = image.shape[:2]
        file_size = Path(image_path).stat().st_size
        
        return {
            'valid': True,
            'width': width,
            'height': height,
            'channels': image.shape[2] if len(image.shape) > 2 else 1,
            'file_size': file_size,
            'file_size_mb': file_size / (1024 * 1024)
        }
    except Exception as e:
        return {'valid': False, 'error': str(e)}


def create_test_image(width: int = 640, height: int = 480, 
                     num_cards: int = 3) -> np.ndarray:
    """
    Create a test image with simulated playing cards.
    
    Args:
        width: Image width
        height: Image height
        num_cards: Number of cards to draw
        
    Returns:
        Test image with drawn cards
    """
    # Create blank image
    image = np.zeros((height, width, 3), dtype=np.uint8)
    image[:] = (50, 50, 50)  # Dark gray background
    
    # Draw cards
    card_width = 80
    card_height = 120
    
    for i in range(num_cards):
        x = 50 + i * (card_width + 20)
        y = height // 2 - card_height // 2
        
        # Draw card background
        cv2.rectangle(image, (x, y), (x + card_width, y + card_height), (255, 255, 255), -1)
        cv2.rectangle(image, (x, y), (x + card_width, y + card_height), (0, 0, 0), 2)
        
        # Draw card content (simplified)
        cv2.putText(image, f"Card {i+1}", (x + 10, y + 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        
    return image


if __name__ == "__main__":
    # Test utility functions
    print("Testing utility functions...")
    
    # Test image creation
    test_image = create_test_image()
    print(f"Created test image with shape: {test_image.shape}")
    
    # Test base64 conversion
    base64_str = image_to_base64(test_image)
    print(f"Base64 string length: {len(base64_str)}")
    
    # Test base64 decoding
    decoded_image = base64_to_image(base64_str)
    print(f"Decoded image shape: {decoded_image.shape}")
    
    # Test camera info
    cameras = get_camera_info()
    print(f"Available cameras: {len([c for c in cameras if c['available']])}")
    
    print("Utility functions test completed!")



