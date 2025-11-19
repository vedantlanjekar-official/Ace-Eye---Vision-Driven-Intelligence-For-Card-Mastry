import os
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """Application settings and configuration."""
    
    # Model Configuration
    model_path: str = Field(default="models/card_detection.pt", description="Path to trained model")
    confidence_threshold: float = Field(default=0.5, ge=0.0, le=1.0, description="Detection confidence threshold")
    nms_threshold: float = Field(default=0.4, ge=0.0, le=1.0, description="Non-maximum suppression threshold")
    max_detections: int = Field(default=100, ge=1, description="Maximum number of detections per image")
    
    # Server Configuration
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, ge=1, le=65535, description="Server port")
    workers: int = Field(default=1, ge=1, description="Number of worker processes")
    
    # Camera Configuration
    camera_width: int = Field(default=640, ge=320, description="Camera frame width")
    camera_height: int = Field(default=480, ge=240, description="Camera frame height")
    camera_fps: int = Field(default=30, ge=1, le=60, description="Camera FPS")
    
    # Dataset Configuration
    dataset_path: str = Field(default="Datasets", description="Path to dataset directory")
    train_split: float = Field(default=0.7, ge=0.0, le=1.0, description="Training set split ratio")
    val_split: float = Field(default=0.2, ge=0.0, le=1.0, description="Validation set split ratio")
    test_split: float = Field(default=0.1, ge=0.0, le=1.0, description="Test set split ratio")
    
    # Logging Configuration
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: Optional[str] = Field(default=None, description="Log file path")
    
    # Development Configuration
    debug: bool = Field(default=False, description="Debug mode")
    reload: bool = Field(default=False, description="Auto-reload on code changes")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

# Global settings instance
settings = Settings()

# Card class mapping (53 classes: 52 cards + JOKER)
CARD_CLASSES = [
    'AS', 'AC', 'AD', 'AH',  # Ace of Spades, Clubs, Diamonds, Hearts
    '2S', '2C', '2D', '2H',  # 2 of Spades, Clubs, Diamonds, Hearts
    '3S', '3C', '3D', '3H',  # 3 of Spades, Clubs, Diamonds, Hearts
    '4S', '4C', '4D', '4H',  # 4 of Spades, Clubs, Diamonds, Hearts
    '5S', '5C', '5D', '5H',  # 5 of Spades, Clubs, Diamonds, Hearts
    '6S', '6C', '6D', '6H',  # 6 of Spades, Clubs, Diamonds, Hearts
    '7S', '7C', '7D', '7H',  # 7 of Spades, Clubs, Diamonds, Hearts
    '8S', '8C', '8D', '8H',  # 8 of Spades, Clubs, Diamonds, Hearts
    '9S', '9C', '9D', '9H',  # 9 of Spades, Clubs, Diamonds, Hearts
    '10S', '10C', '10D', '10H',  # 10 of Spades, Clubs, Diamonds, Hearts
    'JS', 'JC', 'JD', 'JH',  # Jack of Spades, Clubs, Diamonds, Hearts
    'QS', 'QC', 'QD', 'QH',  # Queen of Spades, Clubs, Diamonds, Hearts
    'KS', 'KC', 'KD', 'KH',  # King of Spades, Clubs, Diamonds, Hearts
    'JOKER'  # Joker
]

# Create necessary directories
def ensure_directories():
    """Create necessary directories if they don't exist."""
    directories = [
        "models",
        "logs",
        "data/train",
        "data/val", 
        "data/test",
        "frontend/static",
        "frontend/templates"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

if __name__ == "__main__":
    ensure_directories()
    print("Configuration loaded successfully!")
    print(f"Model path: {settings.model_path}")
    print(f"Confidence threshold: {settings.confidence_threshold}")
    print(f"Server: {settings.host}:{settings.port}")

