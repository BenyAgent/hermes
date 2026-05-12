"""
Session Bootstrap v1.0 — 新会话启动记忆加载
===========================================
每个新 CodeBuddy 会话启动时，自动从 Hindsight 加载天团记忆

用法:
  1. 新会话启动时执行: python session_bootstrap.py
  2. 或导入: from session_bootstrap import bootstrap_session; context = bootstrap_session()

加载内容:
  - Hindsight 最近7天记忆 (recall)
  - Obsidian 最新快照摘要
  - 当前活跃任务列表
  - Agent 仪表盘摘要
"""

import sys
import os
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from hermes_hindsight_client import create_hermes_controller
from hermes_memory_manager import HermesMemoryManager


def bootstrap_session(agent_id: str = 'HermesAgent') -> dict:
    """
    新会话启动时自动加载天团记忆上下文

    Returns:
        {
            'recent_memories': [...],      # 最近7天记忆
            'active_tasks': [...],         # 活跃任务
            'agent_summary': {...},        # Agent仪表盘
            'latest_snapshot': str,        # 最新快照路径
            'context_text': str,           # 格式化的上下文文本
        }
    """
    print(f'\n{"="*60}')
    print(f' 天团记忆中枢 — 会话启动加载')
    print(f' 时间: {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")} UTC')
    print(f' 加载者: {agent_id}')
    print(f'{"="*60}\n')

    # 1. 连接 Hindsight
    client = create_hermes_controller()

    try:
        # 2. 加载最近记忆
        print('[1/4] 加载 Hindsight 最近记忆...')
        recent = client.recall('天团', max_tokens=4096)
        recent_list = [m.model_dump() if hasattr(m, 'model_dump') else m
                       for m in recent]
        print(f'      ✓ {len(recent_list)} 条记忆')

        # 3. 识别活跃任务
        print('[2/4] 识别活跃任务...')
        active_tasks = []
        for mem in recent_list:
            text = mem.get('text', '')
            if '[TASK_START]' in text and '[TASK_COMPLETE]' not in text:
                # 任务启动但未完成
                active_tasks.append({
                    'text': text[:100],
                    'id': mem.get('id', '?')[:8],
                    'agent': extract_agent(text),
                })
        print(f'      ✓ {len(active_tasks)} 个活跃任务')

        # 4. Agent仪表盘
        print('[3/4] 加载 Agent 仪表盘...')
        mgr = HermesMemoryManager()
        dashboard = mgr.dashboard()
        mgr.close()

        # 5. Obsidian 快照
        print('[4/4] 检查 Obsidian 地面真相...')
        obsidian_path = 'E:/Obsidian/天团知识库/Hindsight快照/_latest_snapshot.md'
        snapshot_info = '未找到'
        if os.path.exists(obsidian_path):
            snapshot_info = obsidian_path
            print(f'      ✓ 最新快照: {snapshot_info}')
        else:
            print(f'      ⚠ 快照未找到')

        # 6. 生成上下文文本
        context_text = format_context(
            recent_list, active_tasks, dashboard, snapshot_info
        )

        print(f'\n{"="*60}')
        print(' 加载完成 — 天团记忆已就绪')
        print(f'{"="*60}\n')

        return {
            'recent_memories': recent_list,
            'active_tasks': active_tasks,
            'agent_summary': dashboard,
            'latest_snapshot': snapshot_info,
            'context_text': context_text,
        }

    finally:
        client.close()


def extract_agent(text: str) -> str:
    """从记忆文本提取Agent名"""
    agents = ['HermesAgent', 'HYDAgent', 'GloAgent', 'ContentAgent',
              'WMAgent', 'CodeAgent', 'BenyAgent']
    for agent in agents:
        if agent in text:
            return agent
    return 'unknown'


def format_context(memories, tasks, dashboard, snapshot) -> str:
    """格式化上下文文本供新会话使用"""
    lines = [
        '',
        '='*60,
        ' 天团记忆上下文 (自动加载)',
        '='*60,
        '',
        f'[系统状态]',
        f'  - 总记忆数: {dashboard.get("total", "?")}',
        f'  - 活跃Agent: {len([a for a in dashboard.get("agents", {}).keys() if a != "unknown"])}',
        f'  - Obsidian快照: {snapshot}',
        '',
        f'[活跃任务] ({len(tasks)}个)',
    ]

    for i, t in enumerate(tasks[:5], 1):
        lines.append(f'  {i}. [{t["agent"]}] {t["text"][:60]}...')

    if len(tasks) > 5:
        lines.append(f'  ... 还有 {len(tasks)-5} 个任务')

    lines.extend([
        '',
        '[最近关键记忆]',
    ])

    # 取最近5条非草稿记忆
    key_mems = [m for m in memories
                if 'draft' not in m.get('text', '').lower()][:5]
    for i, m in enumerate(key_mems, 1):
        text = m.get('text', '')[:70]
        mtype = m.get('type', '?')
        lines.append(f'  {i}. [{mtype}] {text}...')

    lines.extend([
        '',
        '[Hindsight 状态]',
        '  - 云端Bank: BenyAI (已连接)',
        '  - 博导身份: hermes-boyu-controller',
        '  - 权限: 写入锁定 (仅Hermes可写)',
        '',
        '提示: 使用 recall("关键词") 检索更多记忆',
        '='*60,
        '',
    ])

    return '\n'.join(lines)


def main():
    """CLI: 新会话启动加载"""
    result = bootstrap_session()
    print(result['context_text'])

    # 可选: 保存到文件供其他工具读取
    output_path = os.path.expanduser('~/.codebuddy/hermes/session_context.txt')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(result['context_text'])
    print(f'[已保存] 上下文已写入: {output_path}')


if __name__ == '__main__':
    main()
