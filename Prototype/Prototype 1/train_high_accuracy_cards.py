#!/usr/bin/env python3
"""
High-Accuracy Card Detection Training
Optimized for maximum accuracy and real-time inference speed
"""

import os
import time
from pathlib import Path
from ultralytics import YOLO
import torch
from loguru import logger

class HighAccuracyCardTrainer:
    def __init__(self):
        self.model_size = "yolov8s"  # Small model for speed
        self.dataset_path = "data/cards/dataset.yaml"
        self.output_dir = "runs/card_detection"
        
    def check_requirements(self):
        """Check if all requirements are met"""
        logger.info("🔍 Checking requirements...")
        
        # Check dataset
        if not Path(self.dataset_path).exists():
            raise FileNotFoundError(f"Dataset not found: {self.dataset_path}")
        
        # Check CUDA availability
        if torch.cuda.is_available():
            device = "cuda"
            logger.info(f"🚀 CUDA available: {torch.cuda.get_device_name()}")
        else:
            device = "cpu"
            logger.warning("⚠️  CUDA not available, using CPU (will be slower)")
        
        logger.info(f"📱 Device: {device}")
        return device
    
    def create_optimized_config(self, device: str):
        """Create optimized training configuration for high accuracy and speed"""
        
        config = {
            # Model configuration
            'model': f'{self.model_size}.pt',
            'data': self.dataset_path,
            'epochs': 200,  # More epochs for better accuracy
            'patience': 30,  # Early stopping patience
            'batch': 16 if device == 'cuda' else 8,  # Larger batch for GPU
            'imgsz': 640,  # Standard YOLO input size
            
            # Learning rate and optimization
            'lr0': 0.001,  # Initial learning rate
            'lrf': 0.01,   # Final learning rate factor
            'momentum': 0.937,
            'weight_decay': 0.0005,
            'warmup_epochs': 3,
            'warmup_momentum': 0.8,
            'warmup_bias_lr': 0.1,
            
            # Data augmentation (aggressive for better generalization)
            'hsv_h': 0.015,  # HSV-Hue augmentation
            'hsv_s': 0.7,    # HSV-Saturation augmentation  
            'hsv_v': 0.4,    # HSV-Value augmentation
            'degrees': 10.0,  # Rotation degrees
            'translate': 0.1, # Translation
            'scale': 0.5,     # Scale augmentation
            'shear': 2.0,     # Shear transformation
            'perspective': 0.0,  # Perspective transformation
            'flipud': 0.0,    # Vertical flip
            'fliplr': 0.5,    # Horizontal flip
            'mosaic': 1.0,    # Mosaic augmentation
            'mixup': 0.0,     # Mixup augmentation
            'copy_paste': 0.0, # Copy-paste augmentation
            
            # Loss function weights
            'box': 7.5,       # Box loss weight
            'cls': 0.5,       # Classification loss weight
            'dfl': 1.5,      # Distribution focal loss weight
            
            # Detection parameters
            'conf': 0.25,     # Confidence threshold
            'iou': 0.7,       # IoU threshold for NMS
            'max_det': 300,   # Maximum detections per image
            
            # Training optimization
            'optimizer': 'AdamW',  # AdamW optimizer
            'cos_lr': True,       # Cosine learning rate scheduler
            'close_mosaic': 10,   # Disable mosaic in last epochs
            'resume': False,      # Resume from last checkpoint
            'amp': True,          # Automatic Mixed Precision
            'fraction': 1.0,      # Dataset fraction to use
            'profile': False,     # Profile ONNX and TensorRT speeds
            'freeze': None,       # Freeze layers
            
            # Validation
            'val': True,          # Validate during training
            'split': 'val',       # Dataset split to use for validation
            'save_json': False,   # Save results to JSON
            'save_hybrid': False, # Save hybrid version of labels
            'verbose': True,      # Verbose output
            
            # Logging and saving
            'project': 'runs/card_detection',
            'name': 'high_accuracy',
            'exist_ok': True,    # Overwrite existing project
            'pretrained': True,   # Use pretrained weights
            'device': device,    # Device to use
            'workers': 8,         # Number of worker threads
            'single_cls': False, # Treat dataset as single-class
            'rect': False,       # Rectangular training
            'overlap_mask': True, # Overlap masks during training
            'mask_ratio': 4,     # Mask downsample ratio
            'dropout': 0.0,      # Dropout rate
            'verbose': True,      # Verbose output
        }
        
        logger.info("⚙️  Optimized configuration created")
        return config
    
    def train_model(self):
        """Train the high-accuracy card detection model"""
        logger.info("🎯 Starting High-Accuracy Card Detection Training")
        logger.info("=" * 60)
        
        # Check requirements
        device = self.check_requirements()
        
        # Create optimized config
        config = self.create_optimized_config(device)
        
        # Load model
        logger.info(f"📦 Loading {self.model_size} model...")
        model = YOLO(f'{self.model_size}.pt')
        
        # Start training
        logger.info("🚀 Starting training...")
        logger.info(f"📊 Dataset: {self.dataset_path}")
        logger.info(f"🎯 Epochs: {config['epochs']}")
        logger.info(f"📱 Device: {device}")
        logger.info(f"📦 Batch size: {config['batch']}")
        
        start_time = time.time()
        
        try:
            # Train the model
            results = model.train(**config)
            
            training_time = time.time() - start_time
            logger.info(f"✅ Training completed in {training_time/3600:.2f} hours")
            
            # Get best model path
            best_model_path = results.save_dir / "weights" / "best.pt"
            logger.info(f"🏆 Best model saved: {best_model_path}")
            
            # Copy best model to models directory
            import shutil
            shutil.copy2(best_model_path, "models/card_detection.pt")
            logger.info("📁 Model copied to models/card_detection.pt")
            
            # Validate the model
            logger.info("🔍 Validating trained model...")
            metrics = model.val(data=self.dataset_path, split='test')
            
            # Print results
            logger.info("📊 Training Results:")
            logger.info(f"   mAP50: {metrics.box.map50:.3f}")
            logger.info(f"   mAP50-95: {metrics.box.map:.3f}")
            logger.info(f"   Precision: {metrics.box.mp:.3f}")
            logger.info(f"   Recall: {metrics.box.mr:.3f}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Training failed: {e}")
            return False
    
    def optimize_for_inference(self):
        """Optimize the trained model for fast inference"""
        logger.info("⚡ Optimizing model for real-time inference...")
        
        model_path = "models/card_detection.pt"
        if not Path(model_path).exists():
            logger.error(f"❌ Model not found: {model_path}")
            return False
        
        try:
            # Load the trained model
            model = YOLO(model_path)
            
            # Export to ONNX for faster inference
            logger.info("📦 Exporting to ONNX format...")
            onnx_path = model.export(format='onnx', optimize=True, simplify=True)
            logger.info(f"✅ ONNX model saved: {onnx_path}")
            
            # Test inference speed
            logger.info("⚡ Testing inference speed...")
            import time
            import numpy as np
            
            # Create dummy input
            dummy_input = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
            
            # Warm up
            for _ in range(5):
                model.predict(dummy_input, verbose=False)
            
            # Time inference
            start_time = time.time()
            for _ in range(10):
                results = model.predict(dummy_input, verbose=False)
            end_time = time.time()
            
            avg_time = (end_time - start_time) / 10
            fps = 1.0 / avg_time
            
            logger.info(f"⚡ Inference Performance:")
            logger.info(f"   Average time: {avg_time*1000:.1f}ms")
            logger.info(f"   FPS: {fps:.1f}")
            
            if fps >= 30:
                logger.info("✅ Real-time performance achieved!")
            elif fps >= 15:
                logger.info("⚠️  Good performance, may need optimization")
            else:
                logger.warning("❌ Performance may be too slow for real-time")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Optimization failed: {e}")
            return False

def main():
    """Main training function"""
    trainer = HighAccuracyCardTrainer()
    
    # Train the model
    success = trainer.train_model()
    
    if success:
        # Optimize for inference
        trainer.optimize_for_inference()
        logger.info("🎉 High-accuracy card detection model ready!")
        logger.info("🚀 Restart the application to use the new model")
    else:
        logger.error("❌ Training failed!")

if __name__ == "__main__":
    main()


