@echo off
REM Hermes MCP Core 启动脚本
REM 版本: 1.0.0
REM 日期: 2026-04-29

echo ========================================
echo   Hermes MCP Core - 中枢指挥官
echo   BenyAI 天团核心模块
echo ========================================
echo.

REM 设置 Python 路径
set PYTHONPATH=c:/Users/Beny/.codebuddy;%PYTHONPATH%

REM 切换到 MCP Core 目录
cd /d c:\Users\Beny\.codebuddy\hermes\mcp_core

REM 检查依赖
echo [1/3] 检查依赖...
python -c "import mcp; print('MCP SDK: OK')" 2>nul
if errorlevel 1 (
    echo [警告] MCP SDK 未安装，正在安装...
    pip install mcp
)

echo [2/3] 验证模块...
python -c "from server import HermesMCPServer; print('Hermes MCP Core: OK')"
if errorlevel 1 (
    echo [错误] 模块验证失败！
    pause
    exit /b 1
)

echo [3/3] 启动服务...
echo.
echo ================================
echo   服务启动中...
echo   按 Ctrl+C 停止服务
echo ================================
echo.

REM 启动 MCP 服务
python server.py

pause
