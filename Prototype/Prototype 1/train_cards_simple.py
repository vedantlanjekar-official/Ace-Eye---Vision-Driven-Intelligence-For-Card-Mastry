#!/usr/bin/env python3
"""
Simplified High-Accuracy Card Detection Training
Reliable training with proper error handling and progress monitoring
"""

import os
import sys
import time
from pathlib import Path
from ultralytics import YOLO
import torch
from loguru import logger

def main():
    """Main training function with error handling"""
    logger.info("🎯 Starting High-Accuracy Card Detection Training")
    logger.info("=" * 60)
    
    try:
        # Check dataset
        dataset_path = "data/cards/dataset.yaml"
        if not Path(dataset_path).exists():
            logger.error(f"❌ Dataset not found: {dataset_path}")
            logger.info("💡 Run prepare_card_dataset.py first")
            return False
        
        # Check device
        device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"📱 Using device: {device}")
        
        # Load model
        logger.info("📦 Loading YOLOv8s model...")
        model = YOLO('yolov8s.pt')
        
        # Training configuration
        config = {
            'data': dataset_path,
            'epochs': 100,  # Reduced for faster training
            'batch': 8,
            'imgsz': 640,
            'device': device,
            'workers': 4,  # Reduced for stability
            'project': 'runs/card_detection',
            'name': 'high_accuracy',
            'exist_ok': True,
            'patience': 20,
            'save': True,
            'val': True,
            'plots': True,
            'verbose': True,
            'conf': 0.5,
            'iou': 0.7,
            'lr0': 0.01,  # Higher learning rate for faster convergence
            'lrf': 0.1,
            'momentum': 0.937,
            'weight_decay': 0.0005,
            'warmup_epochs': 3,
            'cos_lr': True,
            'hsv_h': 0.015,
            'hsv_s': 0.7,
            'hsv_v': 0.4,
            'degrees': 10.0,
            'translate': 0.1,
            'scale': 0.5,
            'shear': 2.0,
            'perspective': 0.0,
            'flipud': 0.0,
            'fliplr': 0.5,
            'mosaic': 1.0,
            'mixup': 0.0,
            'copy_paste': 0.0,
            'box': 7.5,
            'cls': 0.5,
            'dfl': 1.5,
            'optimizer': 'AdamW',
            'close_mosaic': 10,
            'amp': True,
            'fraction': 1.0,
            'profile': False,
            'freeze': None,
            'multi_scale': False,
            'overlap_mask': True,
            'mask_ratio': 4,
            'dropout': 0.0,
            'save_json': False,
            'save_hybrid': False,
            'save_period': -1,
            'cache': False,
            'single_cls': False,
            'rect': False,
            'resume': False,
            'pretrained': True,
            'deterministic': True,
            'seed': 0,
            'compile': False,
            'split': 'val',
            'save_txt': False,
            'save_conf': False,
            'save_crop': False,
            'show_labels': True,
            'show_conf': True,
            'show_boxes': True,
            'line_width': None,
            'format': 'torchscript',
            'keras': False,
            'optimize': False,
            'int8': False,
            'dynamic': False,
            'simplify': True,
            'opset': None,
            'workspace': None,
            'nms': False,
            'agnostic_nms': False,
            'retina_masks': False,
            'embed': None,
            'show': False,
            'save_frames': False,
            'vid_stride': 1,
            'stream_buffer': False,
            'visualize': False,
            'augment': False,
            'classes': None,
            'half': False,
            'dnn': False,
            'source': None,
            'vid_stride': 1,
            'stream_buffer': False,
            'visualize': False,
            'augment': False,
            'agnostic_nms': False,
            'classes': None,
            'retina_masks': False,
            'embed': None,
            'show': False,
            'save_frames': False,
            'save_txt': False,
            'save_conf': False,
            'save_crop': False,
            'show_labels': True,
            'show_conf': True,
            'show_boxes': True,
            'line_width': None,
            'format': 'torchscript',
            'keras': False,
            'optimize': False,
            'int8': False,
            'dynamic': False,
            'simplify': True,
            'opset': None,
            'workspace': None,
            'nms': False,
            'agnostic_nms': False,
            'retina_masks': False,
            'embed': None,
            'show': False,
            'save_frames': False,
            'vid_stride': 1,
            'stream_buffer': False,
            'visualize': False,
            'augment': False,
            'classes': None,
            'half': False,
            'dnn': False,
            'source': None
        }
        
        logger.info("🚀 Starting training...")
        logger.info(f"📊 Dataset: {dataset_path}")
        logger.info(f"🎯 Epochs: {config['epochs']}")
        logger.info(f"📱 Device: {device}")
        logger.info(f"📦 Batch size: {config['batch']}")
        
        start_time = time.time()
        
        # Start training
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
        metrics = model.val(data=dataset_path, split='test')
        
        # Print results
        logger.info("📊 Training Results:")
        logger.info(f"   mAP50: {metrics.box.map50:.3f}")
        logger.info(f"   mAP50-95: {metrics.box.map:.3f}")
        logger.info(f"   Precision: {metrics.box.mp:.3f}")
        logger.info(f"   Recall: {metrics.box.mr:.3f}")
        
        logger.info("🎉 High-accuracy card detection model ready!")
        logger.info("🚀 Restart the application to use the new model")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Training failed: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)


