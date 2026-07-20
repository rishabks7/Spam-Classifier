@echo off
title SpamShield AI — Backend Setup
color 0A

echo.
echo  ============================================
echo   SpamShield AI — Installing Backend
echo  ============================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python not found! Install Python 3.8+ first.
    echo  Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo  [OK] Python found.
echo.
echo  [*] Creating virtual environment...
python -m venv venv

echo  [*] Activating virtual environment...
call venv\Scripts\activate.bat

echo  [*] Installing dependencies...
pip install -r requirements.txt --quiet

echo.
echo  ============================================
echo   Installation Complete!
echo   Run start_backend.bat to launch the server
echo  ============================================
echo.
pause
