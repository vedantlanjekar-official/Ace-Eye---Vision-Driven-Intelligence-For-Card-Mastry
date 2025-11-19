# 🃏 CardVision AI - Quick Reference

## 🚀 Quick Commands

```bash
# Setup & Installation
python setup.py                      # Automated setup
pip install -r requirements.txt      # Manual install

# Data Preparation
python scripts/prepare_data.py       # Prepare dataset

# Training
python scripts/train_model.py        # Train model
python scripts/evaluate_model.py     # Evaluate model

# Run Application
python main.py                       # Start server
python main.py --port 8001          # Custom port
python main.py --reload             # Development mode

# Docker
docker-compose up --build           # Build and run
docker-compose down                 # Stop

# Testing
pytest tests/ -v                    # Run tests
pytest tests/ --cov                 # With coverage
```

## 📡 API Quick Reference

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Web UI |
| `/health` | GET | Health check |
| `/predict` | POST | Image prediction |
| `/config` | GET/POST | Configuration |
| `/stats` | GET | Statistics |
| `/ws` | WS | Real-time stream |

## 🎯 Key Files

```
main.py                    # Start here
setup.py                   # Setup script
requirements.txt           # Dependencies
config/settings.py         # Configuration
backend/api.py            # API server
scripts/prepare_data.py   # Data prep
scripts/train_model.py    # Training
```

## ⚙️ Key Settings

```python
CONFIDENCE_THRESHOLD=0.5   # Detection confidence
NMS_THRESHOLD=0.4          # NMS IoU threshold
PORT=8000                  # Server port
CAMERA_WIDTH=640           # Camera width
CAMERA_HEIGHT=480          # Camera height
```

## 📊 Expected Performance

- **Accuracy**: >95% mAP@0.5
- **CPU Speed**: 30-60 FPS
- **GPU Speed**: 100+ FPS
- **Latency**: <50ms
- **Memory**: 2-4GB

## 🎴 Card Classes (53)

**Spades (13)**: AS, 2S, 3S, 4S, 5S, 6S, 7S, 8S, 9S, 10S, JS, QS, KS  
**Clubs (13)**: AC, 2C, 3C, 4C, 5C, 6C, 7C, 8C, 9C, 10C, JC, QC, KC  
**Diamonds (13)**: AD, 2D, 3D, 4D, 5D, 6D, 7D, 8D, 9D, 10D, JD, QD, KD  
**Hearts (13)**: AH, 2H, 3H, 4H, 5H, 6H, 7H, 8H, 9H, 10H, JH, QH, KH  
**Joker (1)**: JOKER

## 🐛 Troubleshooting

**Model not found**: Run `python scripts/train_model.py`  
**Camera issues**: Check browser permissions  
**Port in use**: Use `--port 8001`  
**Import errors**: Run `pip install -r requirements.txt`  
**Low FPS**: Reduce resolution or use GPU

## 📚 Documentation

- `README.md` - Overview
- `GETTING_STARTED.md` - Setup guide
- `docs/API.md` - API docs
- `docs/USAGE.md` - Usage guide
- `docs/DEPLOYMENT.md` - Deploy guide
- `PROJECT_SUMMARY.md` - Full summary

## 🔗 Quick Links

- Web UI: http://localhost:8000
- Health: http://localhost:8000/health
- Config: http://localhost:8000/config
- Stats: http://localhost:8000/stats

## 💡 Tips

1. ✅ Use good lighting
2. ✅ Keep cards flat and visible
3. ✅ Use GPU for best performance
4. ✅ Start with default settings
5. ✅ Check logs for errors

---

**Need Help?** Check `GETTING_STARTED.md` or documentation in `docs/`


