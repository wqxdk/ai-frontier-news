@echo off
title AI Frontier News
cd /d "%~dp0"

echo ======================================
echo    🚀 AI Frontier News
echo    Loading your daily AI intelligence
echo ======================================
echo.

echo [*] Checking dependencies...
pip install -r requirements.txt -q 2>nul

echo [*] Starting application...
echo.
start http://localhost:8501
streamlit run app.py --server.headless true

pause
