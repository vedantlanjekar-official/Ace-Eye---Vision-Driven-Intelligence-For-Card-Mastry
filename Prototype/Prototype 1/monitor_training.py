#!/usr/bin/env python3
"""
Training Progress Monitor
Monitor the high-accuracy card detection training progress
"""

import os
import time
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
from loguru import logger

def check_training_status():
    """Check if training is still running"""
    import psutil
    
    python_processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info']):
        try:
            if 'python' in proc.info['name'].lower():
                python_processes.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    return python_processes

def get_training_progress():
    """Get training progress from results.csv"""
    results_file = Path("runs/card_detection/high_accuracy/results.csv")
    
    if not results_file.exists():
        return None
    
    try:
        df = pd.read_csv(results_file)
        if len(df) == 0:
            return None
        
        latest_epoch = df.iloc[-1]
        return {
            'epoch': latest_epoch.get('epoch', 0),
            'train_loss': latest_epoch.get('train/box_loss', 0),
            'val_loss': latest_epoch.get('val/box_loss', 0),
            'mAP50': latest_epoch.get('metrics/mAP50(B)', 0),
            'mAP50_95': latest_epoch.get('metrics/mAP50-95(B)', 0),
            'precision': latest_epoch.get('metrics/precision(B)', 0),
            'recall': latest_epoch.get('metrics/recall(B)', 0),
            'total_epochs': 200
        }
    except Exception as e:
        logger.error(f"Error reading results: {e}")
        return None

def plot_training_progress():
    """Plot training progress"""
    results_file = Path("runs/card_detection/high_accuracy/results.csv")
    
    if not results_file.exists():
        logger.warning("Results file not found")
        return
    
    try:
        df = pd.read_csv(results_file)
        
        if len(df) == 0:
            logger.warning("No training data found")
            return
        
        # Create plots
        fig, axes = plt.subplots(2, 2, figsize=(12, 8))
        fig.suptitle('Card Detection Training Progress', fontsize=16)
        
        # Loss plot
        axes[0, 0].plot(df['epoch'], df['train/box_loss'], label='Train Loss', color='blue')
        axes[0, 0].plot(df['epoch'], df['val/box_loss'], label='Val Loss', color='red')
        axes[0, 0].set_title('Training Loss')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Loss')
        axes[0, 0].legend()
        axes[0, 0].grid(True)
        
        # mAP plot
        axes[0, 1].plot(df['epoch'], df['metrics/mAP50(B)'], label='mAP50', color='green')
        axes[0, 1].plot(df['epoch'], df['metrics/mAP50-95(B)'], label='mAP50-95', color='orange')
        axes[0, 1].set_title('Mean Average Precision')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('mAP')
        axes[0, 1].legend()
        axes[0, 1].grid(True)
        
        # Precision/Recall plot
        axes[1, 0].plot(df['epoch'], df['metrics/precision(B)'], label='Precision', color='purple')
        axes[1, 0].plot(df['epoch'], df['metrics/recall(B)'], label='Recall', color='brown')
        axes[1, 0].set_title('Precision & Recall')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('Score')
        axes[1, 0].legend()
        axes[1, 0].grid(True)
        
        # Learning rate plot
        if 'lr/pg0' in df.columns:
            axes[1, 1].plot(df['epoch'], df['lr/pg0'], label='Learning Rate', color='red')
            axes[1, 1].set_title('Learning Rate')
            axes[1, 1].set_xlabel('Epoch')
            axes[1, 1].set_ylabel('LR')
            axes[1, 1].legend()
            axes[1, 1].grid(True)
        
        plt.tight_layout()
        plt.savefig('training_progress.png', dpi=150, bbox_inches='tight')
        logger.info("📊 Training progress plot saved as 'training_progress.png'")
        
    except Exception as e:
        logger.error(f"Error plotting training progress: {e}")

def main():
    """Main monitoring function"""
    logger.info("📊 Card Detection Training Monitor")
    logger.info("=" * 50)
    
    # Check if training is running
    processes = check_training_status()
    if processes:
        logger.info(f"🔄 Training processes running: {len(processes)}")
        for proc in processes:
            logger.info(f"   PID {proc['pid']}: CPU {proc['cpu_percent']:.1f}%, Memory {proc['memory_info'].rss/1024/1024:.1f}MB")
    else:
        logger.warning("⚠️  No training processes found")
    
    # Get training progress
    progress = get_training_progress()
    if progress:
        logger.info("📈 Training Progress:")
        logger.info(f"   Epoch: {progress['epoch']}/{progress['total_epochs']} ({progress['epoch']/progress['total_epochs']*100:.1f}%)")
        logger.info(f"   Train Loss: {progress['train_loss']:.4f}")
        logger.info(f"   Val Loss: {progress['val_loss']:.4f}")
        logger.info(f"   mAP50: {progress['mAP50']:.3f}")
        logger.info(f"   mAP50-95: {progress['mAP50_95']:.3f}")
        logger.info(f"   Precision: {progress['precision']:.3f}")
        logger.info(f"   Recall: {progress['recall']:.3f}")
        
        # Check if training is complete
        if progress['epoch'] >= progress['total_epochs']:
            logger.info("✅ Training completed!")
        elif progress['mAP50'] > 0.95:
            logger.info("🎯 High accuracy achieved!")
        elif progress['mAP50'] > 0.90:
            logger.info("🎯 Good accuracy achieved!")
        elif progress['mAP50'] > 0.80:
            logger.info("📈 Training progressing well!")
        else:
            logger.info("🔄 Training in early stages...")
    else:
        logger.warning("⚠️  No training progress data found")
    
    # Plot training progress
    plot_training_progress()
    
    # Check for completed model
    best_model = Path("runs/card_detection/high_accuracy/weights/best.pt")
    if best_model.exists():
        logger.info(f"✅ Best model found: {best_model}")
        logger.info(f"   Size: {best_model.stat().st_size/1024/1024:.1f}MB")
        logger.info(f"   Modified: {time.ctime(best_model.stat().st_mtime)}")
    
    # Check for copied model
    copied_model = Path("models/card_detection.pt")
    if copied_model.exists():
        logger.info(f"✅ Model copied to: {copied_model}")
        logger.info(f"   Size: {copied_model.stat().st_size/1024/1024:.1f}MB")
        logger.info(f"   Modified: {time.ctime(copied_model.stat().st_mtime)}")

if __name__ == "__main__":
    main()


