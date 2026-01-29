@echo off
SETLOCAL

REM Check if venv exists
IF NOT EXIST "venv" (
    echo Virtual environment not found. Setting up...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo Installing dependencies...
    pip install --upgrade pip
    pip install -r requirements.txt
) ELSE (
    echo Using existing virtual environment.
    call venv\Scripts\activate.bat
)

REM Run the monitor
echo Starting Secure File Monitor...
python main.py monitor start --config secure_file_monitor/config.yaml

pause
