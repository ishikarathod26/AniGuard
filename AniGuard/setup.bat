@echo off
echo ==============================================
echo        Welcome to AniGuard Setup
echo ==============================================

cd /d "%~dp0"

echo [1/3] Installing Python Dependencies...
pip install -r requirements.txt
if %ERRORLEVEL% neq 0 (
    echo Failed to install dependencies. Please ensure Python is installed and added to PATH.
    pause
    exit /b
)

echo.
echo [2/3] Downloading Pre-trained Models...
python download_model.py
if %ERRORLEVEL% neq 0 (
    echo Failed to download models. Please check your internet connection.
    pause
    exit /b
)

echo.
echo [3/3] Setup complete! Starting AniGuard...
python main.py

pause
