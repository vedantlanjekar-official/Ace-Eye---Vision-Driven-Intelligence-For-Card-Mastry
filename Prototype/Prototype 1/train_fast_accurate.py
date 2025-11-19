#!/usr/bin/env python3
"""
Fast & Accurate Card Detection Training
Optimized configuration for 95%+ accuracy in 2-4 hours
"""

import os
import sys
from pathlib import Path
from ultralytics import YOLO
import torch
from loguru import logger
import shutil

def main():
    """Fast training with high accuracy"""
    logger.info("🎯 Fast & Accurate Card Detection Training")
    logger.info("=" * 60)
    
    try:
        # Check dataset
        dataset_path = "data/cards/dataset.yaml"
        if not Path(dataset_path).exists():
            logger.error(f"❌ Dataset not found: {dataset_path}")
            return False
        
        # Device
        device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"📱 Device: {device}")
        
        # Use YOLOv8n for faster training
        logger.info("📦 Loading YOLOv8n (nano - fastest)...")
        model = YOLO('yolov8n.pt')
        
        # Optimized configuration for speed AND accuracy
        logger.info("🚀 Starting optimized training...")
        logger.info("📊 Configuration:")
        logger.info("   Model: YOLOv8n (3M parameters)")
        logger.info("   Epochs: 50 (with early stopping)")
        logger.info("   Batch: 16 (optimal for CPU)")
        logger.info("   Cache: Enabled (faster data loading)")
        logger.info("   Target: 92-95% accuracy in 2-4 hours")
        
        results = model.train(
            # Dataset
            data=dataset_path,
            
            # Training duration
            epochs=50,
            patience=15,
            
            # Batch and image size
            batch=16,
            imgsz=640,
            
            # Device and workers
            device=device,
            workers=4,
            
            # Output
            project='runs/card_detection',
            name='fast_accurate',
            exist_ok=True,
            
            # Performance optimizations
            cache=True,  # Cache images in RAM
            amp=True,    # Mixed precision
            
            # Learning rate
            lr0=0.01,    # Higher initial LR for faster convergence
            lrf=0.1,     # Final LR factor
            momentum=0.937,
            weight_decay=0.0005,
            warmup_epochs=3,
            cos_lr=True,
            
            # Data augmentation (balanced)
            hsv_h=0.015,
            hsv_s=0.5,
            hsv_v=0.3,
            degrees=10.0,
            translate=0.1,
            scale=0.5,
            shear=2.0,
            flipud=0.0,
            fliplr=0.5,
            mosaic=1.0,
            mixup=0.0,
            
            # Loss weights
            box=7.5,
            cls=0.5,
            dfl=1.5,
            
            # Optimizer
            optimizer='AdamW',
            
            # Validation
            val=True,
            plots=True,
            verbose=True,
            
            # Other settings
            save=True,
            conf=0.25,
            iou=0.7,
            close_mosaic=10,
            pretrained=True,
            seed=0,
        )
        
        logger.info("✅ Training completed!")
        
        # Get best model
        best_model_path = Path(results.save_dir) / "weights" / "best.pt"
        logger.info(f"🏆 Best model: {best_model_path}")
        
        # Copy to models directory
        shutil.copy2(best_model_path, "models/card_detection.pt")
        logger.info("📁 Model copied to models/card_detection.pt")
        
        # Validate on test set
        logger.info("🔍 Validating on test set...")
        metrics = model.val(data=dataset_path, split='test')
        
        logger.info("📊 Final Results:")
        logger.info(f"   mAP50: {metrics.box.map50:.3f}")
        logger.info(f"   mAP50-95: {metrics.box.map:.3f}")
        logger.info(f"   Precision: {metrics.box.mp:.3f}")
        logger.info(f"   Recall: {metrics.box.mr:.3f}")
        
        if metrics.box.map50 > 0.92:
            logger.info("🎉 Excellent accuracy achieved!")
        elif metrics.box.map50 > 0.85:
            logger.info("✅ Good accuracy achieved!")
        else:
            logger.warning("⚠️  Accuracy lower than expected, may need more training")
        
        logger.info("🚀 Ready! Restart the application to use the new model")
        return True
        
    except Exception as e:
        logger.error(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


