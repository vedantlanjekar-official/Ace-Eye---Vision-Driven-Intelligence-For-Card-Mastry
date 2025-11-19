#!/usr/bin/env python3
"""
High-Accuracy Card Detection Dataset Preparation
Splits the playing card dataset into train/val/test sets for optimal training
"""

import os
import shutil
import random
from pathlib import Path
from typing import List, Tuple
import yaml

def get_all_files() -> Tuple[List[str], List[str]]:
    """Get all image and annotation files"""
    images_dir = Path("Datasets/Images/Images")
    labels_dir = Path("Datasets/YOLO_Annotations/YOLO_Annotations")
    
    # Get all image files
    image_files = []
    for ext in ['.jpg', '.jpeg', '.png', '.bmp']:
        image_files.extend(list(images_dir.glob(f"*{ext}")))
    
    # Get corresponding label files
    label_files = []
    for img_file in image_files:
        label_file = labels_dir / f"{img_file.stem}.txt"
        if label_file.exists():
            label_files.append(label_file)
        else:
            print(f"Warning: No label file for {img_file.name}")
    
    # Filter to only include pairs that exist
    valid_pairs = []
    for img_file in image_files:
        label_file = labels_dir / f"{img_file.stem}.txt"
        if label_file.exists():
            valid_pairs.append((img_file, label_file))
    
    print(f"Found {len(valid_pairs)} valid image-label pairs")
    return [pair[0] for pair in valid_pairs], [pair[1] for pair in valid_pairs]

def split_dataset(image_files: List[Path], label_files: List[Path], 
                 train_ratio: float = 0.8, val_ratio: float = 0.15, test_ratio: float = 0.05) -> Tuple[List, List, List]:
    """Split dataset into train/val/test sets"""
    
    # Ensure ratios sum to 1.0
    total_ratio = train_ratio + val_ratio + test_ratio
    if abs(total_ratio - 1.0) > 0.001:
        raise ValueError(f"Ratios must sum to 1.0, got {total_ratio}")
    
    # Shuffle the data
    combined = list(zip(image_files, label_files))
    random.shuffle(combined)
    
    # Calculate split indices
    total_files = len(combined)
    train_end = int(total_files * train_ratio)
    val_end = train_end + int(total_files * val_ratio)
    
    # Split the data
    train_data = combined[:train_end]
    val_data = combined[train_end:val_end]
    test_data = combined[val_end:]
    
    print(f"Dataset split:")
    print(f"  Train: {len(train_data)} files ({len(train_data)/total_files*100:.1f}%)")
    print(f"  Val:   {len(val_data)} files ({len(val_data)/total_files*100:.1f}%)")
    print(f"  Test:  {len(test_data)} files ({len(test_data)/total_files*100:.1f}%)")
    
    return train_data, val_data, test_data

def copy_files(data_split: List[Tuple[Path, Path]], split_name: str):
    """Copy files to the appropriate directories"""
    images_dir = Path(f"data/cards/{split_name}/images")
    labels_dir = Path(f"data/cards/{split_name}/labels")
    
    # Ensure directories exist
    images_dir.mkdir(parents=True, exist_ok=True)
    labels_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Copying {len(data_split)} files to {split_name} set...")
    
    for img_file, label_file in data_split:
        # Copy image
        shutil.copy2(img_file, images_dir / img_file.name)
        # Copy label
        shutil.copy2(label_file, labels_dir / label_file.name)
    
    print(f"✓ {split_name} set prepared: {len(data_split)} files")

def create_dataset_yaml():
    """Create dataset.yaml configuration file"""
    
    # Define all 52 playing cards + jokers
    card_names = [
        # Hearts
        "AH", "2H", "3H", "4H", "5H", "6H", "7H", "8H", "9H", "TH", "JH", "QH", "KH",
        # Diamonds  
        "AD", "2D", "3D", "4D", "5D", "6D", "7D", "8D", "9D", "TD", "JD", "QD", "KD",
        # Clubs
        "AC", "2C", "3C", "4C", "5C", "6C", "7C", "8C", "9C", "TC", "JC", "QC", "KC",
        # Spades
        "AS", "2S", "3S", "4S", "5S", "6S", "7S", "8S", "9S", "TS", "JS", "QS", "KS",
        # Jokers
        "JOKER"
    ]
    
    dataset_config = {
        'path': 'data/cards',
        'train': 'train/images',
        'val': 'val/images', 
        'test': 'test/images',
        'nc': len(card_names),
        'names': card_names
    }
    
    with open('data/cards/dataset.yaml', 'w') as f:
        yaml.dump(dataset_config, f, default_flow_style=False)
    
    print(f"✓ Created dataset.yaml with {len(card_names)} card classes")
    return dataset_config

def main():
    """Main dataset preparation function"""
    print("🎯 Preparing High-Accuracy Card Detection Dataset")
    print("=" * 60)
    
    # Set random seed for reproducible splits
    random.seed(42)
    
    # Get all files
    image_files, label_files = get_all_files()
    
    if len(image_files) == 0:
        print("❌ No image files found!")
        return
    
    if len(image_files) != len(label_files):
        print(f"⚠️  Mismatch: {len(image_files)} images, {len(label_files)} labels")
    
    # Split dataset (80% train, 15% val, 5% test)
    train_data, val_data, test_data = split_dataset(image_files, label_files)
    
    # Copy files to appropriate directories
    copy_files(train_data, "train")
    copy_files(val_data, "val") 
    copy_files(test_data, "test")
    
    # Create dataset configuration
    dataset_config = create_dataset_yaml()
    
    print("\n✅ Dataset preparation complete!")
    print(f"📊 Total files: {len(image_files)}")
    print(f"📁 Train: {len(train_data)} files")
    print(f"📁 Val: {len(val_data)} files") 
    print(f"📁 Test: {len(test_data)} files")
    print(f"🏷️  Classes: {dataset_config['nc']} card types")
    print(f"📄 Config: data/cards/dataset.yaml")
    
    print("\n🚀 Ready for high-accuracy training!")

if __name__ == "__main__":
    main()


