@echo off
REM 天团 GitHub 自动同步 v1.0
REM 用法: tiantuan_git_sync.bat [commit message]
REM 位置: ~/.codebuddy/hermes/

cd /d "%~dp0"

set MSG=%~1
if "%MSG%"=="" set MSG=天团自动同步 %date:~0,10%

echo [G10] 天团 GitHub 自动同步...
echo.

REM Stage all changes
git add -A 2>nul

REM Check if there are changes
git diff --cached --quiet 2>nul
if %errorlevel%==0 (
    echo [G10] 无变更，跳过提交
    exit /b 0
)

REM Commit
git commit -m "%MSG%"
if %errorlevel% neq 0 (
    echo [G10] 提交失败
    exit /b 1
)

REM Push
git push origin master 2>&1
if %errorlevel% neq 0 (
    echo [G10] Push 失败 — 检查 GitHub 认证配置
    echo   运行: git config --global credential.helper manager
    exit /b 1
)

echo [G10] 同步完成: %MSG%
