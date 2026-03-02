@echo off
REM Schedule automated price tracker to run daily

echo Setting up automated price tracker...
echo.

REM Get the current directory
set SCRIPT_DIR=%~dp0
set PYTHON_SCRIPT=%SCRIPT_DIR%automated_tracker.py

echo Script location: %PYTHON_SCRIPT%
echo.

REM Create scheduled task to run daily at 9 AM
schtasks /create /tn "iPhone Price Tracker" /tr "python %PYTHON_SCRIPT%" /sc daily /st 09:00 /f

if %errorlevel% equ 0 (
    echo.
    echo SUCCESS: Automated price tracker scheduled!
    echo Task will run daily at 9:00 AM
    echo.
    echo To view the task:
    echo   schtasks /query /tn "iPhone Price Tracker"
    echo.
    echo To run manually:
    echo   schtasks /run /tn "iPhone Price Tracker"
    echo.
    echo To delete the task:
    echo   schtasks /delete /tn "iPhone Price Tracker" /f
) else (
    echo.
    echo ERROR: Failed to create scheduled task
    echo Please run this script as Administrator
)

pause
