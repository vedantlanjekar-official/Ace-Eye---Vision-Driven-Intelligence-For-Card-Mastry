"""
Data preparation pipeline for CardVision AI.
Handles dataset splitting, YOLO format conversion, and data validation.
"""

import os
import json
import shutil
import random
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import cv2
import numpy as np
from sklearn.model_selection import train_test_split
from loguru import logger

from config.settings import settings, CARD_CLASSES, ensure_directories


class DatasetPreparator:
    """Handles dataset preparation and splitting for training."""
    
    def __init__(self, dataset_path: str = None):
        self.dataset_path = Path(dataset_path or settings.dataset_path)
        self.images_path = self.dataset_path / "Images" / "Images"
        self.annotations_path = self.dataset_path / "YOLO_Annotations" / "YOLO_Annotations"
        self.annotation_json = self.dataset_path / "annotation.json"
        
        # Output directories
        self.output_dir = Path("data")
        self.train_dir = self.output_dir / "train"
        self.val_dir = self.output_dir / "val"
        self.test_dir = self.output_dir / "test"
        
        ensure_directories()
        
    def validate_dataset(self) -> bool:
        """Validate that the dataset is properly structured."""
        logger.info("Validating dataset structure...")
        
        # Check if required directories exist
        required_paths = [
            self.images_path,
            self.annotations_path,
            self.annotation_json
        ]
        
        for path in required_paths:
            if not path.exists():
                logger.error(f"Required path not found: {path}")
                return False
                
        # Check if we have images and annotations
        image_files = list(self.images_path.glob("*.jpg"))
        annotation_files = list(self.annotations_path.glob("*.txt"))
        
        logger.info(f"Found {len(image_files)} images and {len(annotation_files)} annotations")
        
        if len(image_files) != len(annotation_files):
            logger.warning("Mismatch between number of images and annotations")
            
        return True
        
    def load_annotations(self) -> Dict:
        """Load COCO format annotations."""
        logger.info("Loading COCO annotations...")
        
        with open(self.annotation_json, 'r') as f:
            annotations = json.load(f)
            
        logger.info(f"Loaded {len(annotations['images'])} images and {len(annotations['annotations'])} annotations")
        return annotations
        
    def create_yolo_dataset_config(self) -> Dict:
        """Create YOLO dataset configuration."""
        dataset_config = {
            'path': str(self.output_dir.absolute()),
            'train': 'train/images',
            'val': 'val/images',
            'test': 'test/images',
            'nc': len(CARD_CLASSES),
            'names': CARD_CLASSES
        }
        
        config_path = self.output_dir / "dataset.yaml"
        with open(config_path, 'w') as f:
            import yaml
            yaml.dump(dataset_config, f, default_flow_style=False)
            
        logger.info(f"Created dataset config at {config_path}")
        return dataset_config
        
    def split_dataset(self, annotations: Dict) -> Tuple[List[str], List[str], List[str]]:
        """Split dataset into train/val/test sets."""
        logger.info("Splitting dataset...")
        
        # Get all image filenames
        image_files = [img['file_name'] for img in annotations['images']]
        
        # First split: train+val vs test
        train_val_files, test_files = train_test_split(
            image_files,
            test_size=settings.test_split,
            random_state=42
        )
        
        # Second split: train vs val
        train_files, val_files = train_test_split(
            train_val_files,
            test_size=settings.val_split / (settings.train_split + settings.val_split),
            random_state=42
        )
        
        logger.info(f"Dataset split: {len(train_files)} train, {len(val_files)} val, {len(test_files)} test")
        
        return train_files, val_files, test_files
        
    def copy_files(self, file_list: List[str], split_name: str) -> None:
        """Copy image and annotation files to split directory."""
        split_dir = self.output_dir / split_name
        images_dir = split_dir / "images"
        labels_dir = split_dir / "labels"
        
        images_dir.mkdir(parents=True, exist_ok=True)
        labels_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Copying {len(file_list)} files to {split_name} split...")
        
        for filename in file_list:
            # Copy image
            src_image = self.images_path / filename
            dst_image = images_dir / filename
            
            if src_image.exists():
                shutil.copy2(src_image, dst_image)
                
            # Copy annotation
            annotation_filename = filename.replace('.jpg', '.txt')
            src_annotation = self.annotations_path / annotation_filename
            dst_annotation = labels_dir / annotation_filename
            
            if src_annotation.exists():
                shutil.copy2(src_annotation, dst_annotation)
                
    def validate_yolo_annotations(self, split_dir: Path) -> None:
        """Validate YOLO format annotations."""
        logger.info(f"Validating YOLO annotations in {split_dir}...")
        
        images_dir = split_dir / "images"
        labels_dir = split_dir / "labels"
        
        invalid_count = 0
        
        for image_file in images_dir.glob("*.jpg"):
            label_file = labels_dir / image_file.name.replace('.jpg', '.txt')
            
            if not label_file.exists():
                logger.warning(f"Missing annotation for {image_file.name}")
                invalid_count += 1
                continue
                
            # Load image to get dimensions
            img = cv2.imread(str(image_file))
            if img is None:
                logger.warning(f"Could not load image {image_file.name}")
                invalid_count += 1
                continue
                
            height, width = img.shape[:2]
            
            # Validate annotation file
            with open(label_file, 'r') as f:
                lines = f.readlines()
                
            for line_num, line in enumerate(lines):
                parts = line.strip().split()
                if len(parts) != 5:
                    logger.warning(f"Invalid annotation format in {label_file.name}:{line_num}")
                    invalid_count += 1
                    continue
                    
                try:
                    class_id = int(parts[0])
                    x, y, w, h = map(float, parts[1:])
                    
                    # Check if coordinates are normalized (0-1)
                    if not (0 <= x <= 1 and 0 <= y <= 1 and 0 <= w <= 1 and 0 <= h <= 1):
                        logger.warning(f"Invalid normalized coordinates in {label_file.name}:{line_num}")
                        invalid_count += 1
                        
                    # Check if class ID is valid
                    if not (0 <= class_id < len(CARD_CLASSES)):
                        logger.warning(f"Invalid class ID {class_id} in {label_file.name}:{line_num}")
                        invalid_count += 1
                        
                except ValueError:
                    logger.warning(f"Invalid annotation values in {label_file.name}:{line_num}")
                    invalid_count += 1
                    
        if invalid_count > 0:
            logger.warning(f"Found {invalid_count} invalid annotations")
        else:
            logger.info("All annotations are valid")
            
    def prepare_dataset(self) -> bool:
        """Main method to prepare the dataset."""
        logger.info("Starting dataset preparation...")
        
        # Validate dataset structure
        if not self.validate_dataset():
            return False
            
        # Load annotations
        annotations = self.load_annotations()
        
        # Create YOLO dataset config
        self.create_yolo_dataset_config()
        
        # Split dataset
        train_files, val_files, test_files = self.split_dataset(annotations)
        
        # Copy files to respective directories
        self.copy_files(train_files, "train")
        self.copy_files(val_files, "val")
        self.copy_files(test_files, "test")
        
        # Validate annotations
        self.validate_yolo_annotations(self.train_dir)
        self.validate_yolo_annotations(self.val_dir)
        self.validate_yolo_annotations(self.test_dir)
        
        logger.info("Dataset preparation completed successfully!")
        return True
        
    def get_dataset_stats(self) -> Dict:
        """Get dataset statistics."""
        stats = {}
        
        for split_name in ["train", "val", "test"]:
            split_dir = self.output_dir / split_name
            images_dir = split_dir / "images"
            labels_dir = split_dir / "labels"
            
            if images_dir.exists():
                image_count = len(list(images_dir.glob("*.jpg")))
                annotation_count = len(list(labels_dir.glob("*.txt")))
                
                stats[split_name] = {
                    "images": image_count,
                    "annotations": annotation_count
                }
                
        return stats


def main():
    """Main function to run dataset preparation."""
    logger.add("logs/data_preparation.log", rotation="10 MB")
    
    preparator = DatasetPreparator()
    
    if preparator.prepare_dataset():
        stats = preparator.get_dataset_stats()
        logger.info(f"Dataset statistics: {stats}")
        print("Dataset preparation completed successfully!")
    else:
        logger.error("Dataset preparation failed!")
        print("Dataset preparation failed!")


if __name__ == "__main__":
    main()



