@echo off
echo ================================================================
echo           Python Installation Test
echo ================================================================
echo.
echo Testing different Python installations...
echo.

echo Test 1: Standard python command
echo --------------------------------
python --version 2>nul
if errorlevel 1 (
    echo [FAILED] python command not found
) else (
    echo [SUCCESS] python command works!
)
echo.

echo Test 2: python3 command
echo --------------------------------
python3 --version 2>nul
if errorlevel 1 (
    echo [FAILED] python3 command not found
) else (
    echo [SUCCESS] python3 command works!
)
echo.

echo Test 3: py launcher
echo --------------------------------
py --version 2>nul
if errorlevel 1 (
    echo [FAILED] py launcher not found
) else (
    echo [SUCCESS] py launcher works!
)
echo.

echo Test 4: Common Python installation paths
echo --------------------------------
echo.

set "FOUND=0"

if exist "C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python311\python.exe" (
    echo [FOUND] Python 3.11 at: C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python311
    "C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python311\python.exe" --version
    set "FOUND=1"
    set "PYTHON_PATH=C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python311\python.exe"
    echo.
)

if exist "C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python310\python.exe" (
    echo [FOUND] Python 3.10 at: C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python310
    "C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python310\python.exe" --version
    set "FOUND=1"
    set "PYTHON_PATH=C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python310\python.exe"
    echo.
)

if exist "C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python312\python.exe" (
    echo [FOUND] Python 3.12 at: C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python312
    "C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python312\python.exe" --version
    set "FOUND=1"
    set "PYTHON_PATH=C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python312\python.exe"
    echo.
)

if exist "C:\Program Files\Python311\python.exe" (
    echo [FOUND] Python 3.11 at: C:\Program Files\Python311
    "C:\Program Files\Python311\python.exe" --version
    set "FOUND=1"
    set "PYTHON_PATH=C:\Program Files\Python311\python.exe"
    echo.
)

if exist "C:\Python311\python.exe" (
    echo [FOUND] Python 3.11 at: C:\Python311
    "C:\Python311\python.exe" --version
    set "FOUND=1"
    set "PYTHON_PATH=C:\Python311\python.exe"
    echo.
)

echo ================================================================
echo                      SUMMARY
echo ================================================================
echo.

if "%FOUND%"=="1" (
    echo [SUCCESS] Python installation found!
    echo.
    echo Found Python at:
    echo %PYTHON_PATH%
    echo.
    echo ================================================================
    echo                 NEXT STEPS
    echo ================================================================
    echo.
    echo Option 1: Add Python to PATH (Permanent)
    echo   1. Press Windows Key
    echo   2. Type: Environment Variables
    echo   3. Click: Edit the system environment variables
    echo   4. Click: Environment Variables button
    echo   5. Under User variables, find Path, click Edit
    echo   6. Click New and add the Python folder path above
    echo   7. Click OK on all windows
    echo   8. Restart Command Prompt
    echo.
    echo Option 2: Use Full Path (Temporary)
    echo   Run commands like this:
    echo   "%PYTHON_PATH%" scripts\prepare_data.py
    echo.
    echo Option 3: Create Quick Launcher
    echo   Double-click: setup_with_full_path.bat
    echo.
) else (
    echo [ERROR] No Python installation found!
    echo.
    echo Please install Python from: https://www.python.org/downloads/
    echo.
    echo IMPORTANT: During installation:
    echo   - Check the box: "Add Python to PATH"
    echo   - This ensures python command works everywhere
    echo.
)

echo ================================================================
pause


