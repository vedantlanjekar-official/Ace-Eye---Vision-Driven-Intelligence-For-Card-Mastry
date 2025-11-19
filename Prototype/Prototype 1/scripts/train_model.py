"""
YOLOv8 training pipeline for CardVision AI.
Includes data augmentation, training, validation, and model export.
"""

import os
import yaml
import torch
from pathlib import Path
from ultralytics import YOLO
from loguru import logger
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Optional, Tuple

from config.settings import settings, CARD_CLASSES, ensure_directories


class CardDetectionTrainer:
    """YOLOv8 trainer for playing card detection."""
    
    def __init__(self, model_size: str = "n", device: str = "auto"):
        """
        Initialize the trainer.
        
        Args:
            model_size: YOLOv8 model size ('n', 's', 'm', 'l', 'x')
            device: Device to use ('cpu', 'cuda', 'auto')
        """
        self.model_size = model_size
        self.device = device
        self.model = None
        self.results = None
        
        # Training configuration - Optimized for HIGH ACCURACY
        self.train_config = {
            # Training parameters
            'epochs': 300,  # Increased from 100 for better convergence
            'batch': 16,  # Keep at 16 for stability
            'imgsz': 640,  # Standard input size
            'device': device,
            'workers': 8,
            'patience': 50,  # Increased patience for better training
            'save': True,
            'save_period': 10,
            'cache': True,
            'project': 'runs/train',
            'name': 'card_detection',
            'exist_ok': True,
            'pretrained': True,
            
            # Optimizer settings - Optimized for accuracy
            'optimizer': 'AdamW',
            'lr0': 0.001,  # Lower initial learning rate for stability
            'lrf': 0.001,  # Lower final learning rate
            'momentum': 0.937,
            'weight_decay': 0.0005,
            'warmup_epochs': 5,  # Longer warmup for better initialization
            'warmup_momentum': 0.8,
            'warmup_bias_lr': 0.1,
            
            # Loss weights - Tuned for card detection
            'box': 7.5,  # Box loss weight
            'cls': 0.5,  # Class loss weight
            'dfl': 1.5,  # Distribution focal loss weight
            
            # Regularization
            'label_smoothing': 0.0,  # No label smoothing for clear card classes
            'nbs': 64,
            'dropout': 0.0,  # No dropout needed with our dataset
            
            # Training modes
            'val': True,
            'plots': True,
            'verbose': True,
            'seed': 42,
            'deterministic': True,
            'single_cls': False,
            'rect': False,  # Don't use rectangular training
            'cos_lr': True,  # Use cosine learning rate schedule for better convergence
            'close_mosaic': 15,  # Increased from 10
            'resume': False,
            'amp': True,  # Automatic Mixed Precision for speed
            'fraction': 1.0,  # Use full dataset
            'profile': False,
            'freeze': None,
            'multi_scale': True,  # Enable multi-scale training for better generalization
        }
        
        # Data augmentation configuration - AGGRESSIVE for higher accuracy
        self.augment_config = {
            # Color augmentation
            'hsv_h': 0.02,  # Slightly increased hue variation
            'hsv_s': 0.7,  # Saturation variation
            'hsv_v': 0.4,  # Value variation
            
            # Geometric augmentation
            'degrees': 10.0,  # Rotation up to ±10 degrees (cards can be tilted)
            'translate': 0.15,  # Increased translation for better generalization
            'scale': 0.6,  # Increased scale variation
            'shear': 2.0,  # Slight shear for perspective variation
            'perspective': 0.0005,  # Small perspective changes
            
            # Flip augmentation
            'flipud': 0.0,  # No upside-down (cards have orientation)
            'fliplr': 0.5,  # Horizontal flip 50% of the time
            
            # Advanced augmentation
            'mosaic': 1.0,  # Always use mosaic (combines 4 images)
            'mixup': 0.1,  # 10% mixup for better generalization
            'copy_paste': 0.1,  # 10% copy-paste augmentation
            
            # Additional augmentations
            'erasing': 0.4,  # Random erasing to handle occlusions
            'crop_fraction': 1.0,  # Use full crop
        }
        
        ensure_directories()
        
    def load_model(self) -> YOLO:
        """Load YOLOv8 model."""
        model_name = f"yolov8{self.model_size}.pt"
        logger.info(f"Loading YOLOv8 model: {model_name}")
        
        self.model = YOLO(model_name)
        logger.info(f"Model loaded successfully on device: {self.model.device}")
        
        return self.model
        
    def prepare_dataset_config(self) -> str:
        """Prepare dataset configuration file."""
        dataset_config = {
            'path': str(Path("data").absolute()),
            'train': 'train/images',
            'val': 'val/images',
            'test': 'test/images',
            'nc': len(CARD_CLASSES),
            'names': CARD_CLASSES
        }
        
        config_path = Path("data/dataset.yaml")
        with open(config_path, 'w') as f:
            yaml.dump(dataset_config, f, default_flow_style=False)
            
        logger.info(f"Dataset config created at {config_path}")
        return str(config_path)
        
    def train(self, dataset_config: str) -> Dict:
        """Train the model."""
        logger.info("Starting model training...")
        
        if self.model is None:
            self.load_model()
            
        # Update training config with augmentation
        train_config = {**self.train_config, **self.augment_config}
        
        # Start training
        self.results = self.model.train(
            data=dataset_config,
            **train_config
        )
        
        logger.info("Training completed!")
        return self.results
        
    def validate(self, dataset_config: str) -> Dict:
        """Validate the trained model."""
        logger.info("Validating model...")
        
        if self.model is None:
            logger.error("No model loaded for validation")
            return {}
            
        # Run validation
        val_results = self.model.val(data=dataset_config)
        
        logger.info("Validation completed!")
        return val_results
        
    def export_model(self, format: str = "onnx") -> str:
        """Export model to different formats."""
        logger.info(f"Exporting model to {format} format...")
        
        if self.model is None:
            logger.error("No model loaded for export")
            return ""
            
        # Export model
        export_path = self.model.export(format=format)
        
        logger.info(f"Model exported to {export_path}")
        return export_path
        
    def save_model(self, path: str = None) -> str:
        """Save the trained model."""
        if path is None:
            path = settings.model_path
            
        logger.info(f"Saving model to {path}")
        
        if self.model is None:
            logger.error("No model loaded for saving")
            return ""
            
        # Create directory if it doesn't exist
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        
        # Save model
        self.model.save(path)
        
        logger.info(f"Model saved to {path}")
        return path
        
    def plot_training_results(self, save_path: str = "training_results.png") -> None:
        """Plot training results."""
        if self.results is None:
            logger.warning("No training results to plot")
            return
            
        logger.info("Plotting training results...")
        
        try:
            # Try to read results CSV file from training run
            csv_path = Path('runs/train/card_detection/results.csv')
            
            if csv_path.exists():
                import pandas as pd
                results_df = pd.read_csv(csv_path)
                results_df.columns = results_df.columns.str.strip()
                
                # Create figure with subplots
                fig, axes = plt.subplots(2, 2, figsize=(15, 10))
                fig.suptitle('Card Detection Training Results', fontsize=16)
                
                # Plot training curves - adapt to actual column names
                if 'train/box_loss' in results_df.columns:
                    axes[0, 0].plot(results_df.index, results_df['train/box_loss'], label='Box Loss')
                if 'train/cls_loss' in results_df.columns:
                    axes[0, 0].plot(results_df.index, results_df['train/cls_loss'], label='Class Loss')
                if 'train/dfl_loss' in results_df.columns:
                    axes[0, 0].plot(results_df.index, results_df['train/dfl_loss'], label='DFL Loss')
                axes[0, 0].set_title('Training Losses')
                axes[0, 0].set_xlabel('Epoch')
                axes[0, 0].set_ylabel('Loss')
                axes[0, 0].legend()
                axes[0, 0].grid(True)
                
                # Validation metrics
                if 'val/box_loss' in results_df.columns:
                    axes[0, 1].plot(results_df.index, results_df['val/box_loss'], label='Val Box Loss')
                if 'val/cls_loss' in results_df.columns:
                    axes[0, 1].plot(results_df.index, results_df['val/cls_loss'], label='Val Class Loss')
                if 'val/dfl_loss' in results_df.columns:
                    axes[0, 1].plot(results_df.index, results_df['val/dfl_loss'], label='Val DFL Loss')
                axes[0, 1].set_title('Validation Losses')
                axes[0, 1].set_xlabel('Epoch')
                axes[0, 1].set_ylabel('Loss')
                axes[0, 1].legend()
                axes[0, 1].grid(True)
                
                # mAP metrics
                map_cols = [col for col in results_df.columns if 'mAP' in col or 'map' in col.lower()]
                for col in map_cols[:2]:  # Plot first two mAP metrics
                    axes[1, 0].plot(results_df.index, results_df[col], label=col)
                axes[1, 0].set_title('mAP Metrics')
                axes[1, 0].set_xlabel('Epoch')
                axes[1, 0].set_ylabel('mAP')
                axes[1, 0].legend()
                axes[1, 0].grid(True)
                
                # Precision and Recall
                if 'metrics/precision(B)' in results_df.columns:
                    axes[1, 1].plot(results_df.index, results_df['metrics/precision(B)'], label='Precision')
                if 'metrics/recall(B)' in results_df.columns:
                    axes[1, 1].plot(results_df.index, results_df['metrics/recall(B)'], label='Recall')
                axes[1, 1].set_title('Precision & Recall')
                axes[1, 1].set_xlabel('Epoch')
                axes[1, 1].set_ylabel('Score')
                axes[1, 1].legend()
                axes[1, 1].grid(True)
                
                plt.tight_layout()
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                plt.close()
                
                logger.info(f"Training results plot saved to {save_path}")
            else:
                logger.warning(f"Results CSV not found at {csv_path}")
                
        except Exception as e:
            logger.error(f"Failed to plot training results: {e}")
            logger.info("Training plots will be available in runs/train/card_detection/ directory")
        
    def get_model_info(self) -> Dict:
        """Get model information and statistics."""
        if self.model is None:
            return {}
            
        info = {
            'model_size': self.model_size,
            'device': str(self.model.device),
            'num_classes': len(CARD_CLASSES),
            'classes': CARD_CLASSES,
            'model_path': settings.model_path
        }
        
        if self.results is not None:
            try:
                # Try to read results from CSV
                csv_path = Path('runs/train/card_detection/results.csv')
                if csv_path.exists():
                    import pandas as pd
                    results_df = pd.read_csv(csv_path)
                    results_df.columns = results_df.columns.str.strip()
                    
                    if len(results_df) > 0:
                        final_metrics = results_df.iloc[-1]
                        
                        # Find mAP columns dynamically
                        map50_col = next((col for col in results_df.columns if 'mAP50' in col and '95' not in col), None)
                        map50_95_col = next((col for col in results_df.columns if 'mAP50-95' in col or 'mAP_0.5:0.95' in col), None)
                        precision_col = next((col for col in results_df.columns if 'precision' in col.lower()), None)
                        recall_col = next((col for col in results_df.columns if 'recall' in col.lower()), None)
                        
                        info.update({
                            'final_mAP50': float(final_metrics[map50_col]) if map50_col else 0.0,
                            'final_mAP50_95': float(final_metrics[map50_95_col]) if map50_95_col else 0.0,
                            'final_precision': float(final_metrics[precision_col]) if precision_col else 0.0,
                            'final_recall': float(final_metrics[recall_col]) if recall_col else 0.0,
                            'total_epochs': len(results_df),
                            'best_epoch': int(results_df[map50_col].idxmax()) if map50_col else 0
                        })
            except Exception as e:
                logger.warning(f"Could not extract model info from results: {e}")
            
        return info


def main():
    """Main function to run training."""
    logger.add("logs/training.log", rotation="10 MB")
    
    # Check if CUDA is available
    device = "cuda" if torch.cuda.is_available() else "cpu"
    logger.info(f"Using device: {device}")
    
    # Initialize trainer
    trainer = CardDetectionTrainer(model_size="n", device=device)
    
    # Prepare dataset config
    dataset_config = trainer.prepare_dataset_config()
    
    # Load model
    trainer.load_model()
    
    # Train model
    results = trainer.train(dataset_config)
    
    # Validate model
    val_results = trainer.validate(dataset_config)
    
    # Save model
    model_path = trainer.save_model()
    
    # Export to ONNX
    onnx_path = trainer.export_model("onnx")
    
    # Plot results
    trainer.plot_training_results()
    
    # Print model info
    info = trainer.get_model_info()
    logger.info(f"Model training completed: {info}")
    
    print("Training completed successfully!")
    print(f"Model saved to: {model_path}")
    print(f"ONNX model saved to: {onnx_path}")


if __name__ == "__main__":
    main()

