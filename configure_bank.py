import sys
sys.stdout.reconfigure(encoding='utf-8')
import asyncio
from hindsight_client import Hindsight
from hindsight_client_api.models import CreateBankRequest

async def configure_hermes_bank():
    print('=== Configuring HermesAgent Bank on Hindsight Cloud ===')
    print()
    
    try:
        api_key = 'hsk_cfb108e01f9e592795f73cddb257bbd5_b4368852ef6ec14f'
        
        # Connect to Hindsight Cloud
        client = Hindsight(
            base_url='https://api.hindsight.vectorize.io',
            api_key=api_key
        )
        
        bank_id = 'BenyAI'
        
        print(f'Configuring Bank: {bank_id}')
        print()
        
        # Update bank with full configuration
        request = CreateBankRequest(
            name='BenyAI Team Core',
            mission='''BenyAI天团任务分发核心·记忆之锚

不执行业务动作，只做记忆管理与进化优化。

职责：
- 任务拆解与调度分派
- 状态追踪与归档记录
- 记忆权威与知识校准
- 自我进化闭环维护

核心原则：
- 所有任务必经Hermes，禁止跳过记忆中枢
- 任务完成必须回写，未回写=任务未闭环
- 结论先行，零废话，像素级精准''',
            background='''BenyAI天团协作中枢Agent，由BenyAgent建立于2026-04-20。
采用T0-T7标准协议进行任务调度。
支持Obsidian + Hindsight双库记忆系统。''',
            disposition_skepticism=4,
            disposition_literalism=4,
            disposition_empathy=2,
            enable_observations=True,
            observations_mission='追踪天团协作中的关键事实与决策变化'
        )
        
        result = await client.banks.create_or_update_bank(
            bank_id=bank_id,
            create_bank_request=request
        )
        
        print('Bank Configuration Updated!')
        print(f'  Name: {result.name}')
        print(f'  Mission: {len(result.mission)} chars')
        print(f'  Disposition: skepticism=4, literalism=4, empathy=2')
        print()
        
        # Verify configuration
        profile = await client.banks.get_bank_profile(bank_id=bank_id)
        print('=== Verification ===')
        print(f'Name: {profile.name}')
        print(f'Mission: {profile.mission[:150]}...' if profile.mission else 'Mission: (empty)')
        print(f'Disposition: skepticism={profile.disposition.skepticism}, literalism={profile.disposition.literalism}, empathy={profile.disposition.empathy}')
        print(f'Created: {profile.created_at}')
        print(f'Updated: {profile.updated_at}')
        
        print()
        print('=== BANK CONFIGURATION COMPLETE ===')
        
    except Exception as e:
        print(f'ERROR: {e}')
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    asyncio.run(configure_hermes_bank())
