"""
High-Accuracy Training Script for CardVision AI
Uses YOLOv8s (small) model with optimized hyperparameters for maximum accuracy.
"""

import os
import sys
import torch
from pathlib import Path
from loguru import logger

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.train_model import CardDetectionTrainer
from config.settings import settings


def train_high_accuracy_model():
    """Train model with configuration optimized for high accuracy."""
    
    logger.add("logs/training_high_accuracy.log", rotation="10 MB")
    
    print("="*70)
    print("🎯 CARDVISION AI - HIGH ACCURACY TRAINING")
    print("="*70)
    print()
    
    # Check device
    device = "cuda" if torch.cuda.is_available() else "cpu"
    logger.info(f"Using device: {device}")
    print(f"✓ Device: {device}")
    
    if device == "cpu":
        print("⚠️  WARNING: Training on CPU will be VERY slow (4-6 hours+)")
        print("   For best results, use a GPU with CUDA support")
    else:
        gpu_name = torch.cuda.get_device_name(0)
        print(f"✓ GPU: {gpu_name}")
    
    print()
    print("Training Configuration:")
    print(f"  • Model: YOLOv8s (Small - Better accuracy than nano)")
    print(f"  • Epochs: 300 (increased for better convergence)")
    print(f"  • Learning Rate: 0.001 (lower for stability)")
    print(f"  • Batch Size: 16")
    print(f"  • Image Size: 640x640")
    print(f"  • Multi-scale Training: Enabled")
    print(f"  • Cosine LR Schedule: Enabled")
    print(f"  • Data Augmentation: Aggressive")
    print()
    
    # Initialize trainer with SMALL model for better accuracy
    trainer = CardDetectionTrainer(model_size="s", device=device)  # Using 's' instead of 'n'
    
    # Prepare dataset config
    logger.info("Preparing dataset configuration...")
    dataset_config = trainer.prepare_dataset_config()
    print(f"✓ Dataset config: {dataset_config}")
    
    # Check if dataset is prepared
    if not Path("data/train/images").exists():
        print()
        print("❌ ERROR: Dataset not prepared!")
        print("   Please run: python scripts/prepare_data.py")
        return False
    
    # Count images
    train_images = len(list(Path("data/train/images").glob("*.jpg")))
    val_images = len(list(Path("data/val/images").glob("*.jpg")))
    test_images = len(list(Path("data/test/images").glob("*.jpg")))
    
    print()
    print(f"Dataset Statistics:")
    print(f"  • Training: {train_images} images")
    print(f"  • Validation: {val_images} images")
    print(f"  • Test: {test_images} images")
    print(f"  • Total: {train_images + val_images + test_images} images")
    print()
    
    # Load model
    logger.info("Loading YOLOv8s model...")
    trainer.load_model()
    print("✓ Model loaded successfully")
    print()
    
    # Estimate training time
    if device == "cuda":
        estimated_time = "1-2 hours"
    else:
        estimated_time = "6-10 hours"
    
    print(f"📊 Estimated training time: {estimated_time}")
    print()
    print("Starting training... This will take a while!")
    print("Progress will be logged to: logs/training_high_accuracy.log")
    print("Training plots will be saved to: runs/train/card_detection/")
    print()
    print("="*70)
    print()
    
    # Train model
    try:
        logger.info("Starting training...")
        results = trainer.train(dataset_config)
        
        print()
        print("="*70)
        print("✅ TRAINING COMPLETED!")
        print("="*70)
        print()
        
        # Validate model
        logger.info("Running validation...")
        print("Running final validation...")
        val_results = trainer.validate(dataset_config)
        
        # Save model
        logger.info("Saving model...")
        model_path = trainer.save_model()
        print(f"✓ Model saved to: {model_path}")
        
        # Export to ONNX
        logger.info("Exporting to ONNX...")
        print("Exporting to ONNX format...")
        onnx_path = trainer.export_model("onnx")
        print(f"✓ ONNX model saved to: {onnx_path}")
        
        # Plot results
        logger.info("Generating training plots...")
        print("Generating training plots...")
        trainer.plot_training_results("training_results_high_accuracy.png")
        
        # Get and display model info
        info = trainer.get_model_info()
        
        print()
        print("="*70)
        print("📊 TRAINING RESULTS")
        print("="*70)
        
        if 'final_mAP50' in info:
            print(f"  • mAP@0.5: {info['final_mAP50']:.4f} ({info['final_mAP50']*100:.2f}%)")
        if 'final_mAP50_95' in info:
            print(f"  • mAP@0.5:0.95: {info['final_mAP50_95']:.4f} ({info['final_mAP50_95']*100:.2f}%)")
        if 'final_precision' in info:
            print(f"  • Precision: {info['final_precision']:.4f} ({info['final_precision']*100:.2f}%)")
        if 'final_recall' in info:
            print(f"  • Recall: {info['final_recall']:.4f} ({info['final_recall']*100:.2f}%)")
        if 'total_epochs' in info:
            print(f"  • Total Epochs: {info['total_epochs']}")
        if 'best_epoch' in info:
            print(f"  • Best Epoch: {info['best_epoch']}")
        
        print()
        print("="*70)
        print()
        print("✅ HIGH ACCURACY MODEL TRAINING COMPLETE!")
        print()
        print("Next steps:")
        print("  1. Test the model: python main.py")
        print("  2. Evaluate: python scripts/evaluate_model.py")
        print("  3. Access web UI: http://localhost:8000")
        print()
        print("="*70)
        
        return True
        
    except KeyboardInterrupt:
        print()
        print("="*70)
        print("⚠️  TRAINING INTERRUPTED BY USER")
        print("="*70)
        print()
        print("The model will be saved at the last checkpoint.")
        print("You can resume training later if needed.")
        return False
        
    except Exception as e:
        print()
        print("="*70)
        print("❌ ERROR DURING TRAINING")
        print("="*70)
        print(f"Error: {e}")
        print()
        print("Check logs for more details: logs/training_high_accuracy.log")
        logger.error(f"Training failed: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = train_high_accuracy_model()
    sys.exit(0 if success else 1)


