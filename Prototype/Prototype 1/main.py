"""
Main application entry point for CardVision AI.
"""

import sys
import argparse
from pathlib import Path
from loguru import logger
import uvicorn

from config.settings import settings, ensure_directories
from backend.api import app


def setup_logging():
    """Setup logging configuration."""
    # Remove default logger
    logger.remove()
    
    # Add console logging
    logger.add(
        sys.stdout,
        level=settings.log_level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
    )
    
    # Add file logging if specified
    if settings.log_file:
        logger.add(
            settings.log_file,
            level=settings.log_level,
            rotation="10 MB",
            retention="7 days",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
        )


def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(description="CardVision AI - Real-time Playing Card Detection")
    parser.add_argument("--host", default=settings.host, help="Host to bind to")
    parser.add_argument("--port", type=int, default=settings.port, help="Port to bind to")
    parser.add_argument("--workers", type=int, default=settings.workers, help="Number of worker processes")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload")
    parser.add_argument("--log-level", default=settings.log_level, help="Log level")
    parser.add_argument("--model-path", default=settings.model_path, help="Path to model file")
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging()
    
    # Ensure directories exist
    ensure_directories()
    
    logger.info("Starting CardVision AI...")
    logger.info(f"Host: {args.host}")
    logger.info(f"Port: {args.port}")
    logger.info(f"Workers: {args.workers}")
    logger.info(f"Model path: {args.model_path}")
    logger.info(f"Log level: {args.log_level}")
    
    # Update settings with command line arguments
    settings.host = args.host
    settings.port = args.port
    settings.workers = args.workers
    settings.log_level = args.log_level
    settings.model_path = args.model_path
    
    # Start the server
    uvicorn.run(
        app,
        host=args.host,
        port=args.port,
        workers=args.workers if not args.reload else 1,
        reload=args.reload,
        log_level=args.log_level.lower(),
        access_log=True
    )


if __name__ == "__main__":
    main()



