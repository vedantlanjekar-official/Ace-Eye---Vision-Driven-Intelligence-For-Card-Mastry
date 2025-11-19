@echo off
set "PYTHON=C:\Users\vedan\AppData\Local\Programs\Python\Python314\python.exe"

echo ================================================================
echo          Running CardVision AI Application
echo ================================================================
echo.
echo Starting server...
echo Once running, open your browser to: http://localhost:8000
echo.
echo Press Ctrl+C to stop the server
echo.
echo ================================================================
echo.

"%PYTHON%" main.py

pause


