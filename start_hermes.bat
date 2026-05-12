@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo.
echo ============================================================
echo   Native Hermes Agent - Startup
echo ============================================================
echo.

if "%1"=="" (
    echo Usage: start_hermes.bat [command]
    echo.
    echo Commands:
    echo   status   - Show Hermes status
    echo   memory   - List memories
    echo   skills   - List skills
    echo   think    - Test thinking
    echo   migrate  - Migrate data
    echo.
    echo Or run: python native_hermes.py [command]
    echo.
) else (
    python native_hermes.py %1 %2 %3 %4 %5
)

echo.
echo ============================================================
