@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo.
echo ============================================================
echo   Hindsight ^<-> Obsidian 每日自动同步
echo ============================================================
echo.

REM 从环境变量读取 API Key
if "%HINDSIGHT_API_KEY%"=="" (
    echo [WARNING] HINDSIGHT_API_KEY 环境变量未设置!
    echo 请在系统环境变量中配置 HINDSIGHT_API_KEY
    exit /b 1
)

echo [%date% %time%] 开始同步...
echo.

python hindsight_obsidian_sync.py daily

echo.
echo ============================================================
echo   同步完成: %date% %time%
echo ============================================================

REM 可选: 推送到 Git 备份
REM cd /d "E:\Obsidian"
REM git add -A
REM git commit -m "Daily Hindsight sync %date%"
REM git push
