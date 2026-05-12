import sys
sys.stdout.reconfigure(encoding='utf-8')
import asyncio
from hindsight_client import Hindsight
from hindsight_client_api.models import CreateBankRequest

async def test_connection():
    print('=== Testing Hindsight Cloud Connection ===')
    print()
    
    try:
        api_key = 'hsk_cfb108e01f9e592795f73cddb257bbd5_b4368852ef6ec14f'
        
        # Connect to Hindsight Cloud
        client = Hindsight(
            base_url='https://api.hindsight.vectorize.io',
            api_key=api_key
        )
        
        print('API Endpoint: https://api.hindsight.vectorize.io')
        print('Bank ID: BenyAI')
        print()
        
        # List existing banks
        result = await client.banks.list_banks()
        print(f'Response type: {type(result)}')
        print(f'Response: {result}')
        
        # Get bank IDs
        bank_ids = list(result)
        print(f'\nFound {len(bank_ids)} bank(s)')
        for bid in bank_ids:
            print(f'  - {bid}')
        
        # Check if BenyAI bank exists
        if 'BenyAI' in bank_ids:
            print()
            print('Bank BenyAI found! Getting profile...')
            try:
                profile = await client.banks.get_bank_profile(bank_id='BenyAI')
                if profile:
                    print(f'  Name: {profile.name}')
                    print(f'  Mission: {profile.mission[:100]}...' if profile.mission else '  Mission: Not set')
                    if hasattr(profile, 'disposition') and profile.disposition:
                        print(f'  Disposition: skepticism={profile.disposition.skepticism_level}, verbosity={profile.disposition.verbosity_level}')
            except Exception as e:
                print(f'  Profile error: {e}')
        else:
            print()
            print('Bank BenyAI not found! Creating...')
            try:
                request = CreateBankRequest(
                    name='BenyAI Team Core',
                    mission='BenyAI天团任务分发核心·记忆之锚\n不执行业务动作，只做记忆管理与进化优化。',
                    background='BenyAI天团协作中枢，负责任务分发、记忆管理与调度优化。',
                    disposition_skepticism=4,
                    disposition_literalism=4,
                    disposition_empathy=2,
                )
                result = await client.banks.create_or_update_bank(
                    bank_id='BenyAI',
                    create_bank_request=request
                )
                print(f'Bank created: {result.name}')
            except Exception as e:
                print(f'Create error: {e}')
        
        print()
        print('=== CONNECTION SUCCESSFUL ===')
        
    except Exception as e:
        print(f'ERROR: {e}')
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    asyncio.run(test_connection())
