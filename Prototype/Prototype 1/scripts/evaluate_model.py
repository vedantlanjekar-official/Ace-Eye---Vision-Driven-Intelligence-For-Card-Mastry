"""
Model evaluation script for CardVision AI.
Evaluates trained model on test set and generates detailed metrics.
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Tuple
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from ultralytics import YOLO
from loguru import logger
import cv2

from config.settings import settings, CARD_CLASSES


class ModelEvaluator:
    """Evaluate trained model performance."""
    
    def __init__(self, model_path: str = None):
        """
        Initialize evaluator.
        
        Args:
            model_path: Path to trained model
        """
        self.model_path = model_path or settings.model_path
        self.model = None
        self.results = None
        
    def load_model(self) -> bool:
        """Load trained model."""
        try:
            logger.info(f"Loading model from {self.model_path}")
            
            if not Path(self.model_path).exists():
                logger.error(f"Model file not found: {self.model_path}")
                return False
                
            self.model = YOLO(self.model_path)
            logger.info("Model loaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            return False
            
    def evaluate_on_test_set(self, dataset_config: str = "data/dataset.yaml") -> Dict:
        """
        Evaluate model on test set.
        
        Args:
            dataset_config: Path to dataset configuration
            
        Returns:
            Evaluation metrics dictionary
        """
        logger.info("Evaluating model on test set...")
        
        if self.model is None:
            logger.error("Model not loaded")
            return {}
            
        # Run validation on test set
        self.results = self.model.val(
            data=dataset_config,
            split='test',
            save_json=True,
            save_hybrid=True,
            conf=settings.confidence_threshold,
            iou=settings.nms_threshold
        )
        
        # Extract metrics
        metrics = {
            'mAP50': float(self.results.box.map50),
            'mAP50_95': float(self.results.box.map),
            'precision': float(self.results.box.p),
            'recall': float(self.results.box.r),
            'f1_score': 2 * (float(self.results.box.p) * float(self.results.box.r)) / 
                       (float(self.results.box.p) + float(self.results.box.r) + 1e-6)
        }
        
        logger.info(f"Evaluation metrics: {metrics}")
        return metrics
        
    def evaluate_per_class(self) -> Dict:
        """
        Get per-class evaluation metrics.
        
        Returns:
            Dictionary with per-class metrics
        """
        if self.results is None:
            logger.error("No evaluation results available")
            return {}
            
        per_class_metrics = {}
        
        # Get per-class AP
        if hasattr(self.results.box, 'ap_class_index'):
            class_indices = self.results.box.ap_class_index
            class_aps = self.results.box.ap
            
            for idx, ap in zip(class_indices, class_aps):
                if idx < len(CARD_CLASSES):
                    class_name = CARD_CLASSES[idx]
                    per_class_metrics[class_name] = {
                        'mAP50': float(ap[0]) if len(ap) > 0 else 0.0,
                        'mAP50_95': float(np.mean(ap)) if len(ap) > 0 else 0.0
                    }
                    
        return per_class_metrics
        
    def plot_confusion_matrix(self, save_path: str = "confusion_matrix.png"):
        """
        Plot confusion matrix if available.
        
        Args:
            save_path: Path to save plot
        """
        if self.results is None or not hasattr(self.results, 'confusion_matrix'):
            logger.warning("Confusion matrix not available")
            return
            
        try:
            conf_matrix = self.results.confusion_matrix.matrix
            
            plt.figure(figsize=(20, 20))
            sns.heatmap(conf_matrix, annot=False, fmt='d', cmap='Blues', 
                       xticklabels=CARD_CLASSES, yticklabels=CARD_CLASSES)
            plt.title('Confusion Matrix - Card Detection')
            plt.xlabel('Predicted')
            plt.ylabel('True')
            plt.tight_layout()
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Confusion matrix saved to {save_path}")
            
        except Exception as e:
            logger.error(f"Failed to plot confusion matrix: {e}")
            
    def plot_pr_curve(self, save_path: str = "pr_curve.png"):
        """
        Plot Precision-Recall curve.
        
        Args:
            save_path: Path to save plot
        """
        logger.info("Plotting PR curve...")
        
        try:
            # Create figure
            plt.figure(figsize=(12, 8))
            
            # Note: YOLOv8 results may not have detailed PR curve data
            # This is a simplified version
            precision = float(self.results.box.p)
            recall = float(self.results.box.r)
            
            plt.plot([0, recall, 1], [1, precision, 0], 'b-', linewidth=2)
            plt.fill_between([0, recall, 1], [1, precision, 0], alpha=0.2)
            
            plt.xlabel('Recall')
            plt.ylabel('Precision')
            plt.title('Precision-Recall Curve')
            plt.grid(True, alpha=0.3)
            plt.xlim([0, 1])
            plt.ylim([0, 1])
            
            # Add metrics text
            f1 = 2 * (precision * recall) / (precision + recall + 1e-6)
            plt.text(0.5, 0.5, f'F1 Score: {f1:.3f}\nPrecision: {precision:.3f}\nRecall: {recall:.3f}',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
                    horizontalalignment='center')
            
            plt.tight_layout()
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            logger.info(f"PR curve saved to {save_path}")
            
        except Exception as e:
            logger.error(f"Failed to plot PR curve: {e}")
            
    def evaluate_inference_speed(self, num_samples: int = 100) -> Dict:
        """
        Evaluate inference speed on test images.
        
        Args:
            num_samples: Number of samples to test
            
        Returns:
            Speed metrics dictionary
        """
        logger.info(f"Evaluating inference speed on {num_samples} samples...")
        
        test_dir = Path("data/test/images")
        if not test_dir.exists():
            logger.error("Test directory not found")
            return {}
            
        # Get test images
        test_images = list(test_dir.glob("*.jpg"))[:num_samples]
        
        if not test_images:
            logger.error("No test images found")
            return {}
            
        # Measure inference times
        inference_times = []
        
        for img_path in test_images:
            img = cv2.imread(str(img_path))
            if img is None:
                continue
                
            import time
            start_time = time.time()
            _ = self.model(img, verbose=False)
            inference_time = time.time() - start_time
            
            inference_times.append(inference_time)
            
        # Calculate statistics
        inference_times = np.array(inference_times)
        
        speed_metrics = {
            'mean_inference_time': float(np.mean(inference_times)),
            'median_inference_time': float(np.median(inference_times)),
            'std_inference_time': float(np.std(inference_times)),
            'min_inference_time': float(np.min(inference_times)),
            'max_inference_time': float(np.max(inference_times)),
            'mean_fps': float(1.0 / np.mean(inference_times)),
            'samples_tested': len(inference_times)
        }
        
        logger.info(f"Speed metrics: {speed_metrics}")
        return speed_metrics
        
    def generate_evaluation_report(self, output_path: str = "evaluation_report.json"):
        """
        Generate comprehensive evaluation report.
        
        Args:
            output_path: Path to save report
        """
        logger.info("Generating evaluation report...")
        
        # Gather all metrics
        report = {
            'model_path': self.model_path,
            'confidence_threshold': settings.confidence_threshold,
            'nms_threshold': settings.nms_threshold,
            'num_classes': len(CARD_CLASSES),
            'classes': CARD_CLASSES
        }
        
        # Add overall metrics
        if self.results is not None:
            report['overall_metrics'] = {
                'mAP50': float(self.results.box.map50),
                'mAP50_95': float(self.results.box.map),
                'precision': float(self.results.box.p),
                'recall': float(self.results.box.r),
                'f1_score': 2 * (float(self.results.box.p) * float(self.results.box.r)) / 
                           (float(self.results.box.p) + float(self.results.box.r) + 1e-6)
            }
            
        # Add per-class metrics
        report['per_class_metrics'] = self.evaluate_per_class()
        
        # Add speed metrics
        report['speed_metrics'] = self.evaluate_inference_speed()
        
        # Save report
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
            
        logger.info(f"Evaluation report saved to {output_path}")
        
        # Print summary
        print("\n" + "=" * 60)
        print("EVALUATION REPORT SUMMARY")
        print("=" * 60)
        
        if 'overall_metrics' in report:
            print("\nOverall Metrics:")
            for key, value in report['overall_metrics'].items():
                print(f"  {key}: {value:.4f}")
                
        if 'speed_metrics' in report:
            print("\nSpeed Metrics:")
            print(f"  Mean Inference Time: {report['speed_metrics']['mean_inference_time']*1000:.2f}ms")
            print(f"  Mean FPS: {report['speed_metrics']['mean_fps']:.2f}")
            
        print("\n" + "=" * 60)


def main():
    """Main evaluation function."""
    logger.add("logs/evaluation.log", rotation="10 MB")
    
    # Initialize evaluator
    evaluator = ModelEvaluator()
    
    # Load model
    if not evaluator.load_model():
        logger.error("Failed to load model, exiting")
        return
        
    # Evaluate on test set
    metrics = evaluator.evaluate_on_test_set()
    
    # Plot visualizations
    evaluator.plot_confusion_matrix("evaluation_confusion_matrix.png")
    evaluator.plot_pr_curve("evaluation_pr_curve.png")
    
    # Generate comprehensive report
    evaluator.generate_evaluation_report("evaluation_report.json")
    
    print("\nEvaluation completed successfully!")
    print("Check the following files for results:")
    print("  - evaluation_report.json")
    print("  - evaluation_confusion_matrix.png")
    print("  - evaluation_pr_curve.png")


if __name__ == "__main__":
    main()


