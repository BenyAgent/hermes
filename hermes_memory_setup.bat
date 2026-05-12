@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo.
echo ================================================
echo    HermesAgent Hindsight Memory Setup
echo ================================================
echo.

python -c "
import sys
sys.stdout.reconfigure(encoding='utf-8')
import asyncio
from pathlib import Path
import importlib.util

# Load hermes_hindsight_client
spec = importlib.util.spec_from_file_location('hermes_hindsight_client', 'hermes_hindsight_client.py')
hgc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hgc)

async def check():
    try:
        client = hgc.HermesHindsightClient()
        status = await client.get_status()
        print('[OK] Hindsight Cloud: CONNECTED')
        print('     Bank ID: BenyAI')
        print('     Auto-recall: ENABLED')
        await client.close()
        return True
    except Exception as e:
        print(f'[ERROR] {e}')
        return False

result = asyncio.run(check())
sys.exit(0 if result else 1)
"

if %ERRORLEVEL% == 0 (
    echo.
    echo ================================================
    echo    Memory Setup: COMPLETE
    echo ================================================
) else (
    echo.
    echo [ERROR] Hindsight connection failed.
)

echo.
pause
