@echo off
REM Quick start script for Windows

echo ========================================
echo AI-Driven Stock and Crypto Analyst
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Create necessary directories
if not exist "logs" mkdir logs
if not exist "models" mkdir models

REM Run the application
echo.
echo Starting dashboard...
echo Dashboard will be available at http://localhost:8050
echo.
python main.py --mode dashboard

pause

