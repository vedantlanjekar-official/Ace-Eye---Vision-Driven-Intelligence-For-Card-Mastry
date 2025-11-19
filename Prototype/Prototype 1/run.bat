@echo off
echo ================================================================
echo         CardVision AI - Starting Application
echo ================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed!
    echo Please run setup.bat first.
    pause
    exit /b 1
)

REM Check if model exists
if not exist "models\card_detection.pt" (
    echo [ERROR] Model not found!
    echo.
    echo Please train the model first:
    echo   python scripts\train_high_accuracy.py
    echo Or run: train.bat
    echo.
    pause
    exit /b 1
)

echo [OK] Model found!
echo.
echo Starting CardVision AI server...
echo.
echo ================================================================
echo   Server will start on: http://localhost:8000
echo ================================================================
echo.
echo Once you see "Application startup complete", open your browser to:
echo   http://localhost:8000
echo.
echo Press Ctrl+C to stop the server
echo.
echo ================================================================
echo.

python main.py

pause


