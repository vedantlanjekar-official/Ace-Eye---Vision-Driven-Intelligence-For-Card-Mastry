# 🎯 High-Accuracy Training Guide

This guide will help you train the CardVision AI model for maximum accuracy.

## Overview

We've optimized the training pipeline with:
- **YOLOv8s (Small)** model for better accuracy than nano
- **300 epochs** (increased from 100)
- **Lower learning rate** (0.001) for stability
- **Aggressive data augmentation**
- **Multi-scale training**
- **Cosine learning rate schedule**

## Expected Performance

| Model | mAP@0.5 | Speed (FPS) | Size |
|-------|---------|-------------|------|
| YOLOv8n | 95%+ | 60-100 | 6MB |
| YOLOv8s | 96-98%+ | 40-80 | 22MB |

**Recommendation**: Use YOLOv8s for production (better accuracy, still fast)

## Prerequisites

Before training, ensure:

1. **Python 3.8+** installed
2. **All dependencies** installed: `pip install -r requirements.txt`
3. **Dataset prepared**: Run `python scripts/prepare_data.py`
4. **GPU available** (optional but highly recommended)

## Validation

First, validate your setup:

```bash
python scripts/validate_setup.py
```

This will check:
- Python environment
- Required packages
- Dataset structure
- Prepared data splits
- Directory structure

## Training Steps

### Option 1: High-Accuracy Training (Recommended)

```bash
python scripts/train_high_accuracy.py
```

**Features:**
- Uses YOLOv8s model (better accuracy)
- 300 epochs
- Optimized hyperparameters
- Progress tracking
- Automatic model export

**Time Estimate:**
- **With GPU**: 1-2 hours
- **CPU only**: 6-10 hours

### Option 2: Standard Training

```bash
python scripts/train_model.py
```

**Features:**
- Uses YOLOv8n model (faster)
- 100 epochs
- Standard configuration

**Time Estimate:**
- **With GPU**: 30-60 minutes
- **CPU only**: 4-6 hours

## Training Configuration

### High-Accuracy Settings

```python
# Model
model_size = 's'  # Small (better than nano)

# Training
epochs = 300
batch = 16
learning_rate = 0.001  # Lower for stability
patience = 50  # Longer patience

# Augmentation
rotation = ±10°
translation = 15%
scale = 60%
mosaic = 100%
mixup = 10%

# Advanced
multi_scale = True
cos_lr = True  # Cosine LR schedule
```

## Monitoring Training

### Real-Time Monitoring

Training progress is logged to:
- **Console**: Real-time progress
- **Logs**: `logs/training.log` or `logs/training_high_accuracy.log`
- **TensorBoard**: `runs/train/card_detection/`

### Viewing TensorBoard

```bash
tensorboard --logdir runs/train
```

Then open: `http://localhost:6006`

## Training Outputs

After training completes, you'll find:

```
models/
└── card_detection.pt        # Trained PyTorch model
└── card_detection.onnx      # ONNX export

runs/train/card_detection/
├── weights/
│   ├── best.pt              # Best checkpoint
│   └── last.pt              # Last checkpoint
├── results.csv              # Training metrics
├── results.png              # Training curves
├── confusion_matrix.png     # Confusion matrix
└── val_batch*.jpg           # Validation examples

training_results_high_accuracy.png  # Training plots
```

## Evaluation

After training, evaluate the model:

```bash
python scripts/evaluate_model.py
```

This generates:
- Detailed metrics (mAP, precision, recall, F1)
- Per-class performance
- Confusion matrix
- PR curves
- Speed benchmarks

## Training Metrics Explained

### Key Metrics

- **mAP@0.5**: Mean Average Precision at IoU=0.5
  - **Target**: >95%
  - **Good**: 95-98%
  - **Excellent**: 98%+

- **mAP@0.5:0.95**: mAP averaged over IoU 0.5 to 0.95
  - **Target**: >85%
  - **Good**: 85-90%
  - **Excellent**: 90%+

- **Precision**: Accuracy of positive predictions
  - **Target**: >90%
  
- **Recall**: Percentage of positives found
  - **Target**: >90%

### Loss Curves

Watch for:
- **Decreasing losses**: Training is working
- **Validation plateau**: May need more epochs
- **Validation increase**: Potential overfitting

## Troubleshooting

### Issue: Out of Memory

**Solution 1**: Reduce batch size
```python
batch = 8  # or even 4
```

**Solution 2**: Reduce image size
```python
imgsz = 512  # instead of 640
```

### Issue: Training Too Slow

**Solution 1**: Use GPU
```bash
# Check GPU availability
python -c "import torch; print(torch.cuda.is_available())"
```

**Solution 2**: Reduce epochs
```python
epochs = 150  # instead of 300
```

**Solution 3**: Use smaller model
```python
model_size = 'n'  # instead of 's'
```

### Issue: Low Accuracy

**Solutions:**

1. **Train longer**
   - Increase epochs to 300+
   - Check if validation loss is still decreasing

2. **Better augmentation**
   - Increase augmentation parameters
   - Add more training data

3. **Larger model**
   - Use YOLOv8m or YOLOv8l
   - Requires more GPU memory

4. **Lower learning rate**
   - Try lr0 = 0.0005
   - May need more epochs

### Issue: Overfitting

**Signs:**
- Training loss decreases but validation increases
- High training accuracy, low validation accuracy

**Solutions:**

1. **More augmentation**
```python
mixup = 0.2  # increase from 0.1
copy_paste = 0.2
```

2. **Early stopping**
```python
patience = 30  # reduce from 50
```

3. **Dropout**
```python
dropout = 0.1
```

## Tips for Best Results

### 1. Data Quality
- Ensure good image quality
- Check annotations are correct
- Remove corrupted images

### 2. Training Strategy
- Start with smaller model (fast iteration)
- Once hyperparameters are good, use larger model
- Always validate on separate test set

### 3. Hyperparameter Tuning
- Learning rate most important
- Try: 0.0005, 0.001, 0.002
- Use cosine LR schedule

### 4. Data Augmentation
- Be aggressive with augmentation
- Cards can appear at many angles
- Various lighting conditions

### 5. Patience
- Don't stop training too early
- Monitor validation metrics
- Wait for plateau before stopping

## Advanced: Custom Training

To customize training further, edit `scripts/train_model.py`:

```python
self.train_config = {
    'epochs': 300,  # Increase for better accuracy
    'batch': 16,    # Reduce if OOM
    'lr0': 0.001,   # Learning rate
    'patience': 50, # Early stopping patience
    # ... more settings
}
```

## Checkpoints and Resume

Training saves checkpoints every 10 epochs.

To resume training:

```python
self.train_config = {
    'resume': True,  # Resume from last checkpoint
    # ... other settings
}
```

Or specify checkpoint:

```bash
python scripts/train_model.py --resume runs/train/card_detection/weights/last.pt
```

## Multi-GPU Training

For multiple GPUs:

```python
self.train_config = {
    'device': '0,1,2,3',  # Use 4 GPUs
    'batch': 64,          # Increase batch size
    # ... other settings
}
```

## Batch Size Guidelines

| GPU Memory | Batch Size |
|------------|------------|
| 4GB | 4-8 |
| 6GB | 8-12 |
| 8GB | 12-16 |
| 12GB+ | 16-32 |

For CPU: Start with batch=4

## Expected Timeline

### Complete Training Flow

```
1. Setup & Validation     : 5-10 minutes
2. Data Preparation       : 5-10 minutes
3. Training (GPU)         : 1-2 hours
   Training (CPU)         : 6-10 hours
4. Evaluation            : 5-10 minutes
5. Testing               : 2-5 minutes
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Total (GPU)              : 2-3 hours
Total (CPU)              : 7-11 hours
```

## After Training

Once training completes:

1. **Test the model**
   ```bash
   python main.py
   ```
   Open: http://localhost:8000

2. **Evaluate performance**
   ```bash
   python scripts/evaluate_model.py
   ```

3. **Check metrics**
   - Review `evaluation_report.json`
   - Check confusion matrix
   - Analyze per-class performance

4. **Deploy**
   - Use Docker for deployment
   - Test with real camera feed
   - Monitor performance in production

## Success Criteria

Your model is ready when:

- ✅ mAP@0.5 > 95%
- ✅ mAP@0.5:0.95 > 85%
- ✅ Precision > 90%
- ✅ Recall > 90%
- ✅ FPS > 30 on target hardware
- ✅ No significant overfitting
- ✅ Good performance on test set

## Questions?

If you encounter issues:

1. Check `logs/training.log`
2. Review training curves in `runs/train/card_detection/`
3. Run validation: `python scripts/validate_setup.py`
4. Check GPU usage: `nvidia-smi` (if using GPU)

---

**Ready to train?**

```bash
# 1. Validate setup
python scripts/validate_setup.py

# 2. Start high-accuracy training
python scripts/train_high_accuracy.py

# 3. Monitor progress
# Watch console output or tail logs/training_high_accuracy.log
```

Good luck with training! 🚀


