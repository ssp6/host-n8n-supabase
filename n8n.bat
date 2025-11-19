@echo off
REM N8N + Supabase + Cloudflare Tunnel Management Script (Windows)
REM This is a convenience wrapper around the Python management script

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python 3 is not installed
    echo Please install Python 3 from https://www.python.org/downloads/
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv\" (
    echo Virtual environment not found. Creating...
    python -m venv venv
    echo Virtual environment created
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if dependencies are installed
python -c "import dotenv" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing dependencies...
    pip install -r requirements.txt
    echo Dependencies installed
)

REM Run the Python script with all arguments
python -m script %*

REM Deactivate virtual environment
call venv\Scripts\deactivate.bat
