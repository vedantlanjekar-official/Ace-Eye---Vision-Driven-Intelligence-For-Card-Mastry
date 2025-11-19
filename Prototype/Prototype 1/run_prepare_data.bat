@echo off
set "PYTHON=C:\Users\vedan\AppData\Local\Programs\Python\Python314\python.exe"

echo ================================================================
echo          Preparing Dataset...
echo ================================================================
echo.

"%PYTHON%" scripts\prepare_data.py

if errorlevel 1 (
    echo.
    echo [ERROR] Data preparation failed!
    echo Check logs\data_preparation.log for details
    pause
    exit /b 1
)

echo.
echo ================================================================
echo Data preparation complete!
echo ================================================================
pause


