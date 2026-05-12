@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo.
echo ================================================
echo    HermesAgent Memory Status
echo ================================================
echo.

python status_check.py

echo.
pause
