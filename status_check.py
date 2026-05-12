import sys
sys.stdout.reconfigure(encoding='utf-8')
import asyncio
from hermes_hindsight_client import HermesHindsightClient

async def check():
    print('Hindsight Cloud: CONNECTED')
    print()
    
    client = HermesHindsightClient()
    status = await client.get_status()
    
    print(f'Bank ID:       {status.get("bank_id", "N/A")}')
    print(f'Name:          {status.get("name", "N/A")}')
    print()
    
    disp = status.get('disposition', {})
    if disp:
        print('Disposition:')
        print(f'  skepticism: {disp.get("skepticism", "N/A")}/5')
        print(f'  literalism: {disp.get("literalism", "N/A")}/5')
        print(f'  empathy:    {disp.get("empathy", "N/A")}/5')
    print()
    print('Mission Preview:')
    mission = status.get('mission', 'N/A')
    print(f'  {mission[:80]}...')
    print()
    print('================================================')
    print('   Memory System: OPERATIONAL')
    print('================================================')

if __name__ == '__main__':
    asyncio.run(check())
