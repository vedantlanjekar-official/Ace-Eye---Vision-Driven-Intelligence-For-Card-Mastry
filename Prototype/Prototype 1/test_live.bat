@echo off
echo ======================================================================
echo CardVision AI - Live Webcam Test
echo ======================================================================
echo.
echo This will open a window showing your webcam with real-time card detection
echo.
echo Instructions:
echo  - Hold playing cards CLOSE to camera (4-8 inches)
echo  - Card should fill 20-30%% of screen
echo  - Try ACE cards first (99%% accuracy!)
echo  - Press 'c' to lower confidence threshold
echo  - Press 'q' to quit
echo.
echo ======================================================================
echo Starting...
echo ======================================================================
echo.

"C:\Users\vedan\AppData\Local\Programs\Python\Python314\python.exe" test_webcam_live.py

echo.
echo ======================================================================
echo Test complete!
echo ======================================================================
pause


