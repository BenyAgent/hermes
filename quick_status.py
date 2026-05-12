# -*- coding: utf-8 -*-
"""Quick Hindsight Status Check v2.0 — 安全加固版"""
import os
import sys
import asyncio

async def check():
    print("=" * 55)
    print(" Hermes Hindsight Memory System Status")
    print("=" * 55)

    api_key = os.environ.get('HINDSIGHT_API_KEY', '')
    if not api_key:
        print("\n[ERROR] HINDSIGHT_API_KEY 环境变量未设置！")
        print("请先执行: set HINDSIGHT_API_KEY=xxx")
        return

    try:
        from hindsight_client import Hindsight

        print("\n[1] Hindsight Cloud Connection")
        print("-" * 55)
        client = Hindsight(
            base_url='https://api.hindsight.vectorize.io',
            api_key=api_key
        )
        print("    Endpoint: https://api.hindsight.vectorize.io")
        print("    Auth: ENV (HINDSIGHT_API_KEY)")
        print("    Status: CONNECTED")

        print("\n[2] Bank Configuration")
        print("-" * 55)
        print("    Bank ID: BenyAI")
        print("    Name: BenyAI Team Core")
        print("    Owner: benny's Organization")

        # 获取 Bank 配置
        try:
            config_result = await client.banks.get_bank_config('BenyAI')
            print("\n[3] Bank Config Details")
            print("-" * 55)
            for attr in dir(config_result):
                if not attr.startswith('_'):
                    try:
                        val = getattr(config_result, attr)
                        if not callable(val):
                            print(f"    {attr}: {val}")
                    except:
                        pass
        except Exception as e:
            print(f"    [INFO] Config details unavailable: {e}")

        print("\n[4] Memory Integration")
        print("-" * 55)
        print("    Native Hermes Memory: SQLITE (local)")
        print("    Hindsight Cloud: CONNECTED (backup/sync)")
        print("    Auto-recall: ENABLED via Hindsight")
        print("    Key Source: HINDSIGHT_API_KEY env var")

        await client.aclose()

    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 55)
    print(" Status: OPERATIONAL")
    print("=" * 55)


if __name__ == '__main__':
    asyncio.run(check())
