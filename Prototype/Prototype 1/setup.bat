@echo off
echo ================================================================
echo            CardVision AI - Complete Setup Script
echo ================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo.
    echo Please install Python 3.8+ from: https://www.python.org/downloads/
    echo.
    echo IMPORTANT: During installation, check "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

echo [OK] Python found!
python --version
echo.

REM Step 1: Upgrade pip
echo ================================================================
echo Step 1: Upgrading pip...
echo ================================================================
python -m pip install --upgrade pip
echo.

REM Step 2: Install dependencies
echo ================================================================
echo Step 2: Installing dependencies...
echo ================================================================
echo This will take 5-10 minutes...
echo.
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies!
    pause
    exit /b 1
)
echo.
echo [OK] Dependencies installed successfully!
echo.

REM Step 3: Create directories
echo ================================================================
echo Step 3: Creating directories...
echo ================================================================
if not exist "models" mkdir models
if not exist "logs" mkdir logs
if not exist "data" mkdir data
if not exist "data\train" mkdir data\train
if not exist "data\val" mkdir data\val
if not exist "data\test" mkdir data\test
echo [OK] Directories created!
echo.

REM Step 4: Prepare dataset
echo ================================================================
echo Step 4: Preparing dataset...
echo ================================================================
echo This will split the data into train/val/test sets...
echo.
python scripts\prepare_data.py
if errorlevel 1 (
    echo [ERROR] Data preparation failed!
    pause
    exit /b 1
)
echo.
echo [OK] Dataset prepared successfully!
echo.

REM Step 5: Validate setup
echo ================================================================
echo Step 5: Validating setup...
echo ================================================================
python scripts\validate_setup.py
echo.

REM Done
echo ================================================================
echo                    SETUP COMPLETE!
echo ================================================================
echo.
echo Next steps:
echo   1. Train the model:
echo      python scripts\train_high_accuracy.py
echo.
echo   2. Run the application:
echo      python main.py
echo.
echo   3. Open browser:
echo      http://localhost:8000
echo.
echo ================================================================
pause


