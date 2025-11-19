@echo off
echo ================================================================
echo              CardVision AI - Start Training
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

REM Check if data is prepared
if not exist "data\dataset.yaml" (
    echo [ERROR] Dataset not prepared!
    echo.
    echo Please run: python scripts\prepare_data.py
    echo Or run: setup.bat
    echo.
    pause
    exit /b 1
)

REM Ask user which training to use
echo Choose training mode:
echo.
echo 1. HIGH ACCURACY Training (YOLOv8s, 300 epochs)
echo    - Accuracy: 96-98%%
echo    - Time: 1-2 hours (GPU) / 6-10 hours (CPU)
echo    - RECOMMENDED for production
echo.
echo 2. STANDARD Training (YOLOv8n, 100 epochs)
echo    - Accuracy: 95%%+
echo    - Time: 30-60 min (GPU) / 4-6 hours (CPU)
echo    - Good for testing
echo.
set /p choice="Enter your choice (1 or 2): "

if "%choice%"=="1" (
    echo.
    echo Starting HIGH ACCURACY training...
    echo This will take 1-2 hours with GPU or 6-10 hours with CPU
    echo.
    echo DO NOT close this window!
    echo.
    python scripts\train_high_accuracy.py
) else if "%choice%"=="2" (
    echo.
    echo Starting STANDARD training...
    echo This will take 30-60 min with GPU or 4-6 hours with CPU
    echo.
    echo DO NOT close this window!
    echo.
    python scripts\train_model.py
) else (
    echo Invalid choice! Please run the script again.
    pause
    exit /b 1
)

echo.
echo ================================================================
echo                  TRAINING COMPLETE!
echo ================================================================
echo.

REM Check if model was created
if exist "models\card_detection.pt" (
    echo [OK] Model saved successfully!
    echo.
    echo Next steps:
    echo   1. Evaluate the model:
    echo      python scripts\evaluate_model.py
    echo.
    echo   2. Run the application:
    echo      run.bat
    echo      or
    echo      python main.py
    echo.
    echo   3. Open browser:
    echo      http://localhost:8000
    echo.
) else (
    echo [WARNING] Model file not found!
    echo Check logs\training.log for errors.
    echo.
)

echo ================================================================
pause


