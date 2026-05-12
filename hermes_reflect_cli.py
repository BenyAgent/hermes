"""
Hermes Reflect CLI — 博导自动反思工具 v1.0
===========================================
Hindsight Reflect 一键触发，多角度分析天团记忆

用法:
  python hermes_reflect_cli.py daily       # 每日全局反思
  python hermes_reflect_cli.py agent HYDAgent  # 单Agent反思
  python hermes_reflect_cli.py topic "质量管理体系"  # 主题反思
  python hermes_reflect_cli.py trend       # 趋势反思
"""

import sys
import os
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from hermes_hindsight_client import create_hermes_controller

REFLECT_QUERIES = {
    'daily': (
        '全面分析天团当日所有工作：成果总结、协作模式、'
        '效率瓶颈、风险预警、改进建议。按Agent维度输出。'
    ),
    'trend': (
        '分析天团近期的能力成长趋势、知识积累方向、'
        '记忆库质量变化。识别下阶段应重点投入的领域。'
    ),
    'quality': (
        '评估天团记忆库的质量：是否存在矛盾记忆？是否有孤立记忆？'
        '是否有过时信息？建议合并或清理的记忆。'
    ),
    'agent': None,   # 动态填充
    'topic': None,   # 动态填充
}


def auto_reflect(query_key: str, *, extra: str = ''):
    """
    触发 Hindsight Reflect 并返回结果

    Args:
        query_key: 'daily' / 'trend' / 'quality' / 'agent' / 'topic'
        extra: 额外上下文 (如 agent名称 或 主题词)
    """
    query = REFLECT_QUERIES.get(query_key, extra)

    if query_key == 'agent' and extra:
        query = f'深度分析{extra}的工作表现、效率模式、协作能力和成长方向'
    elif query_key == 'topic' and extra:
        query = f'分析天团关于"{extra}"的所有记忆：关键发现、待解决问题、建议行动'

    client = create_hermes_controller()
    timestamp = datetime.now(timezone.utc).isoformat()

    print(f'\n{"="*60}')
    print(f' Hermes Reflect | {query_key.upper()} | {timestamp[:19]}')
    print(f'{"="*60}')
    print(f' Query: {query[:80]}...')
    print()

    try:
        result = client.reflect(query)

        if result['status'] == 'success':
            reflection = result['result']
            print(reflection)
            print()

            # 存入 Hindsight
            retain_result = client.retain(
                f'[REFLECT][{query_key}][{timestamp}] {reflection[:300]}',
            )

            print(f'{"="*60}')
            print(f' Stored: {retain_result["status"]}')
            print(f' Ctrl: hermes-boyu-controller')
            print(f'{"="*60}')

            return {
                'status': 'success',
                'reflection': reflection,
                'query_key': query_key,
                'timestamp': timestamp,
            }
        else:
            print(f'Reflect failed: {result.get("error", "unknown")}')
            return {'status': 'error', 'error': result.get('error')}

    finally:
        client.close()


def main():
    if len(sys.argv) < 2:
        print('Hermes Reflect CLI — 博导自动反思工具')
        print()
        print('Commands:')
        print('  daily              - 每日全局反思')
        print('  trend              - 趋势分析')
        print('  quality            - 记忆库质量评估')
        print('  agent <name>       - 单Agent深度分析')
        print('  topic <keyword>    - 主题分析')
        print('  all                - 全维度反思 (daily+trend+quality)')
        return

    cmd = sys.argv[1].lower()

    if cmd == 'all':
        for key in ['daily', 'trend', 'quality']:
            auto_reflect(key)
            print('\n')
    elif cmd == 'agent' and len(sys.argv) > 2:
        auto_reflect('agent', extra=sys.argv[2])
    elif cmd == 'topic' and len(sys.argv) > 2:
        auto_reflect('topic', extra=' '.join(sys.argv[2:]))
    elif cmd in REFLECT_QUERIES:
        auto_reflect(cmd)
    else:
        print(f'Unknown: {cmd}')


if __name__ == '__main__':
    main()
