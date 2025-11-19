"""
Pre-training validation script.
Validates all requirements before starting training.
"""

import sys
from pathlib import Path
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import CARD_CLASSES


def validate_environment():
    """Validate Python environment and dependencies."""
    print("Checking Python environment...")
    
    errors = []
    warnings = []
    
    # Check Python version
    if sys.version_info < (3, 8):
        errors.append("Python 3.8+ required")
    else:
        print(f"  ✓ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    
    # Check required packages
    required_packages = {
        'torch': 'PyTorch',
        'ultralytics': 'YOLOv8',
        'cv2': 'OpenCV',
        'numpy': 'NumPy',
        'pandas': 'Pandas',
        'yaml': 'PyYAML',
        'sklearn': 'scikit-learn'
    }
    
    for package, name in required_packages.items():
        try:
            __import__(package)
            print(f"  ✓ {name}")
        except ImportError:
            errors.append(f"{name} not installed")
    
    # Check CUDA
    try:
        import torch
        if torch.cuda.is_available():
            print(f"  ✓ CUDA available - {torch.cuda.get_device_name(0)}")
        else:
            warnings.append("CUDA not available - training will be slower")
            print(f"  ⚠ CUDA not available (CPU only)")
    except:
        pass
    
    return errors, warnings


def validate_dataset():
    """Validate dataset structure and files."""
    print("\nChecking dataset...")
    
    errors = []
    warnings = []
    
    # Check dataset directory
    dataset_path = Path("Datasets")
    if not dataset_path.exists():
        errors.append("Datasets directory not found")
        return errors, warnings
    
    print(f"  ✓ Dataset directory exists")
    
    # Check subdirectories
    images_path = dataset_path / "Images" / "Images"
    annotations_path = dataset_path / "YOLO_Annotations" / "YOLO_Annotations"
    annotation_json = dataset_path / "annotation.json"
    
    if not images_path.exists():
        errors.append(f"Images directory not found: {images_path}")
    else:
        image_count = len(list(images_path.glob("*.jpg")))
        print(f"  ✓ Found {image_count} images")
        if image_count < 1000:
            warnings.append(f"Low image count: {image_count}")
    
    if not annotations_path.exists():
        errors.append(f"Annotations directory not found: {annotations_path}")
    else:
        annotation_count = len(list(annotations_path.glob("*.txt")))
        print(f"  ✓ Found {annotation_count} annotations")
    
    if not annotation_json.exists():
        errors.append(f"annotation.json not found: {annotation_json}")
    else:
        print(f"  ✓ annotation.json exists")
        
        # Validate JSON structure
        try:
            with open(annotation_json, 'r') as f:
                data = json.load(f)
            
            if 'images' in data and 'annotations' in data and 'categories' in data:
                print(f"  ✓ Valid COCO format")
                print(f"    - {len(data['images'])} images")
                print(f"    - {len(data['annotations'])} annotations")
                print(f"    - {len(data['categories'])} categories")
            else:
                errors.append("Invalid COCO format in annotation.json")
        except Exception as e:
            errors.append(f"Error reading annotation.json: {e}")
    
    return errors, warnings


def validate_prepared_data():
    """Validate prepared dataset splits."""
    print("\nChecking prepared data...")
    
    errors = []
    warnings = []
    
    data_path = Path("data")
    
    if not data_path.exists():
        warnings.append("Data not prepared yet - run prepare_data.py first")
        return errors, warnings
    
    # Check splits
    for split in ['train', 'val', 'test']:
        split_path = data_path / split
        if not split_path.exists():
            warnings.append(f"{split} split not found")
            continue
        
        images_path = split_path / "images"
        labels_path = split_path / "labels"
        
        if not images_path.exists() or not labels_path.exists():
            warnings.append(f"{split} split incomplete")
            continue
        
        image_count = len(list(images_path.glob("*.jpg")))
        label_count = len(list(labels_path.glob("*.txt")))
        
        print(f"  ✓ {split}: {image_count} images, {label_count} labels")
        
        if image_count != label_count:
            warnings.append(f"{split} split: image/label mismatch")
    
    # Check dataset.yaml
    yaml_path = data_path / "dataset.yaml"
    if not yaml_path.exists():
        warnings.append("dataset.yaml not found")
    else:
        print(f"  ✓ dataset.yaml exists")
    
    return errors, warnings


def validate_directories():
    """Validate required directories exist."""
    print("\nChecking directories...")
    
    errors = []
    
    required_dirs = [
        'models',
        'logs',
        'backend',
        'config',
        'scripts',
        'utils'
    ]
    
    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        if dir_path.exists():
            print(f"  ✓ {dir_name}/")
        else:
            print(f"  ⚠ {dir_name}/ missing (will be created)")
            try:
                dir_path.mkdir(parents=True, exist_ok=True)
                print(f"    Created {dir_name}/")
            except Exception as e:
                errors.append(f"Failed to create {dir_name}/: {e}")
    
    return errors, []


def main():
    """Main validation function."""
    print("="*70)
    print("🔍 PRE-TRAINING VALIDATION")
    print("="*70)
    print()
    
    all_errors = []
    all_warnings = []
    
    # Run validations
    errors, warnings = validate_environment()
    all_errors.extend(errors)
    all_warnings.extend(warnings)
    
    errors, warnings = validate_directories()
    all_errors.extend(errors)
    all_warnings.extend(warnings)
    
    errors, warnings = validate_dataset()
    all_errors.extend(errors)
    all_warnings.extend(warnings)
    
    errors, warnings = validate_prepared_data()
    all_errors.extend(errors)
    all_warnings.extend(warnings)
    
    # Print summary
    print()
    print("="*70)
    print("📊 VALIDATION SUMMARY")
    print("="*70)
    print()
    
    if all_errors:
        print("❌ ERRORS FOUND:")
        for error in all_errors:
            print(f"  • {error}")
        print()
        print("Please fix these errors before training.")
        print()
        return False
    
    if all_warnings:
        print("⚠️  WARNINGS:")
        for warning in all_warnings:
            print(f"  • {warning}")
        print()
    
    if not all_errors:
        print("✅ ALL VALIDATIONS PASSED!")
        print()
        print("You are ready to train the model:")
        print("  python scripts/train_model.py          # Standard training")
        print("  python scripts/train_high_accuracy.py  # High accuracy training")
        print()
    
    print("="*70)
    return not all_errors


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


