@echo off
REM ================================================================
REM  天团 GitHub 手动同步 v1.0
REM  ⚠️ 安全警告: 本脚本仅限手动调用，禁止自动触发、禁止Hook调用
REM  ⚠️ 调用前须经Beny明示授权 + @HM审批
REM  ⚠️ 违反宪章§十铁律二 → 自动三级熔断
REM ================================================================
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
