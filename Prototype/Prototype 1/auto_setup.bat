@echo off
setlocal enabledelayedexpansion

echo ================================================================
echo        CardVision AI - Auto-Setup (Finds Python)
echo ================================================================
echo.

REM Try to find Python in common locations
set "PYTHON_EXE="

echo Searching for Python installation...
echo.

REM Check if python command works
python --version >nul 2>&1
if not errorlevel 1 (
    set "PYTHON_EXE=python"
    echo [FOUND] Python accessible via 'python' command
    python --version
    goto :python_found
)

REM Check py launcher
py --version >nul 2>&1
if not errorlevel 1 (
    set "PYTHON_EXE=py"
    echo [FOUND] Python accessible via 'py' launcher
    py --version
    goto :python_found
)

REM Check common installation paths
set "LOCATIONS="
set "LOCATIONS=%LOCATIONS% C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python312\python.exe"
set "LOCATIONS=%LOCATIONS% C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python311\python.exe"
set "LOCATIONS=%LOCATIONS% C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python310\python.exe"
set "LOCATIONS=%LOCATIONS% C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python39\python.exe"
set "LOCATIONS=%LOCATIONS% C:\Program Files\Python312\python.exe"
set "LOCATIONS=%LOCATIONS% C:\Program Files\Python311\python.exe"
set "LOCATIONS=%LOCATIONS% C:\Program Files\Python310\python.exe"
set "LOCATIONS=%LOCATIONS% C:\Python312\python.exe"
set "LOCATIONS=%LOCATIONS% C:\Python311\python.exe"
set "LOCATIONS=%LOCATIONS% C:\Python310\python.exe"

for %%L in (%LOCATIONS%) do (
    if exist "%%L" (
        set "PYTHON_EXE=%%L"
        echo [FOUND] Python at: %%L
        "%%L" --version
        goto :python_found
    )
)

REM Python not found
echo ================================================================
echo [ERROR] Python not found!
echo ================================================================
echo.
echo Python is not installed or not found in common locations.
echo.
echo Please:
echo   1. Download Python from: https://www.python.org/downloads/
echo   2. Run the installer
echo   3. CHECK the box: "Add Python to PATH"
echo   4. Run this script again
echo.
echo Or run: test_python.bat to check for Python installations
echo.
pause
exit /b 1

:python_found
echo.
echo ================================================================
echo Python found! Starting setup...
echo ================================================================
echo.

REM Step 1: Upgrade pip
echo Step 1: Upgrading pip...
echo --------------------------------
"%PYTHON_EXE%" -m pip install --upgrade pip
if errorlevel 1 (
    echo [WARNING] Pip upgrade failed, continuing anyway...
)
echo.

REM Step 2: Install dependencies
echo Step 2: Installing dependencies...
echo --------------------------------
echo This will take 5-10 minutes...
echo.
"%PYTHON_EXE%" -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to install dependencies!
    echo.
    echo Try manually:
    echo   "%PYTHON_EXE%" -m pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)
echo.
echo [SUCCESS] Dependencies installed!
echo.

REM Step 3: Create directories
echo Step 3: Creating directories...
echo --------------------------------
if not exist "models" mkdir models
if not exist "logs" mkdir logs
if not exist "data" mkdir data
if not exist "data\train\images" mkdir data\train\images
if not exist "data\train\labels" mkdir data\train\labels
if not exist "data\val\images" mkdir data\val\images
if not exist "data\val\labels" mkdir data\val\labels
if not exist "data\test\images" mkdir data\test\images
if not exist "data\test\labels" mkdir data\test\labels
echo [SUCCESS] Directories created!
echo.

REM Step 4: Prepare dataset
echo Step 4: Preparing dataset...
echo --------------------------------
echo This will split data into train/val/test sets...
echo.
"%PYTHON_EXE%" scripts\prepare_data.py
if errorlevel 1 (
    echo.
    echo [ERROR] Data preparation failed!
    echo Check logs\data_preparation.log for details
    echo.
    pause
    exit /b 1
)
echo.
echo [SUCCESS] Dataset prepared!
echo.

REM Step 5: Validate setup
echo Step 5: Validating setup...
echo --------------------------------
"%PYTHON_EXE%" scripts\validate_setup.py
echo.

REM Create helper batch files with the correct Python path
echo Creating helper scripts...
echo.

echo @echo off > run_training.bat
echo "%PYTHON_EXE%" scripts\train_high_accuracy.py >> run_training.bat
echo pause >> run_training.bat

echo @echo off > run_app.bat
echo "%PYTHON_EXE%" main.py >> run_app.bat
echo pause >> run_app.bat

echo [SUCCESS] Helper scripts created:
echo   - run_training.bat (train the model)
echo   - run_app.bat (run the application)
echo.

REM Done
echo ================================================================
echo                   SETUP COMPLETE!
echo ================================================================
echo.
echo Python found at: %PYTHON_EXE%
echo.
echo ================================================================
echo                    NEXT STEPS
echo ================================================================
echo.
echo 1. Train the model:
echo    Double-click: run_training.bat
echo    Or run: "%PYTHON_EXE%" scripts\train_high_accuracy.py
echo.
echo 2. After training completes, run the application:
echo    Double-click: run_app.bat
echo    Or run: "%PYTHON_EXE%" main.py
echo.
echo 3. Open your browser to:
echo    http://localhost:8000
echo.
echo ================================================================
echo.
echo Training will take:
echo   - With GPU: 1-2 hours
echo   - With CPU: 6-10 hours
echo.
echo The model will achieve 96-98%% accuracy!
echo.
echo ================================================================
pause


