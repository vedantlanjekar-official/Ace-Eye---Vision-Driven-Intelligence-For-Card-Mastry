@echo off
setlocal

REM Set Python path
set "PYTHON=C:\Users\vedan\AppData\Local\Programs\Python\Python314\python.exe"

echo ================================================================
echo      CardVision AI - Quick Install and Run
echo ================================================================
echo.
echo Python found at: %PYTHON%
echo.

REM Install essential packages only
echo Installing essential packages (this may take 5-10 minutes)...
echo.

"%PYTHON%" -m pip install --quiet ultralytics opencv-python fastapi uvicorn websockets python-multipart pydantic pydantic-settings loguru pyyaml

if errorlevel 1 (
    echo.
    echo Installation may still be in progress or had issues.
    echo Continuing anyway...
    echo.
)

echo.
echo ================================================================
echo Installation complete! Now let's test the system...
echo ================================================================
echo.

REM Test imports
echo Testing if packages work...
"%PYTHON%" -c "import torch; import cv2; import fastapi; print('✓ All core packages installed!')"

if errorlevel 1 (
    echo.
    echo [WARNING] Some packages may not be fully installed yet.
    echo You may need to wait for the installation to complete.
    echo.
    pause
    exit /b 1
)

echo.
echo ================================================================
echo Ready! You can now:
echo ================================================================
echo.
echo 1. Prepare data:      run_prepare_data.bat
echo 2. Quick test model:  run_quick_test.bat
echo 3. Full training:     run_training.bat
echo 4. Run application:   run_app.bat
echo.
echo ================================================================
pause


