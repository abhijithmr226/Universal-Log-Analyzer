@echo off
REM Universal Log Analyzer - Simple Startup Script
echo.
echo ========================================
echo   Universal Log Analyzer - Startup
echo ========================================
echo.

REM Navigate to project directory
cd /d C:\Users\abhijith\Documents\Github-Projects\Log-Analyzer

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies (if needed)
echo.
echo Checking dependencies...
pip install -q -r requirements.txt

REM Start application
echo.
echo ========================================
echo   Starting Application...
echo ========================================
echo.
echo Access at: http://localhost:5000
echo Press CTRL+C to stop
echo.

python run.py

pause
