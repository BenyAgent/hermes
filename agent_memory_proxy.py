"""
AgentMemoryProxy v1.0 — 天团Agent统一记忆代理
=============================================
所有天团Agent使用此代理访问Hindsight，实现权限管控

权限:
  ✅ recall(query)        — 全Agent直通
  ✅ submit_memory(text)  — 全Agent草稿提交
  ✅ emergency_recall(q)  — 逃生舱只读
  ❌ retain(text)         — 仅Hermes (经HermesMemoryHub)
  ❌ reflect(topic)       — 仅Hermes

用法:
  from agent_memory_proxy import AgentMemoryProxy
  mem = AgentMemoryProxy('ContentAgent')
  results = mem.recall('SEO strategy')
  mem.submit_memory('关键词research发现...')
"""

import sys
from pathlib import Path
from typing import List, Dict, Optional

sys.path.insert(0, str(Path(__file__).parent))

from hermes_hindsight_client import create_agent_proxy
from hermes_memory_hub import HermesMemoryHub, create_tiantuan_hub


class AgentMemoryProxy:
    """
    天团Agent统一记忆代理

    所有Agent (非Hermes) 通过此代理访问Hindsight:
    - 读取直接通 → recall()
    - 写入提交审核 → submit_memory()
    - 紧急只读 → emergency_recall()
    """

    def __init__(self, agent_id: str, session_id: str = ''):
        self.agent_id = agent_id
        self.session_id = session_id
        self._client = create_agent_proxy(agent_id, session_id)

        # 连接到 HermesMemoryHub
        self._hub = create_tiantuan_hub()

        print(f'[AgentMemoryProxy] {agent_id} connected | '
              f'write=SUBMIT_ONLY | review_by=hermes-boyu-controller')

    # ── 读取 (直通) ─────────────────────────────────
    def recall(
        self, query: str, max_tokens: int = 2048
    ) -> List[Dict]:
        """
        检索记忆 — 直通Hindsight，零延迟

        Usage:
            results = proxy.recall('heat shrink tubing SEO')
            for r in results:
                print(r.model_dump()['text'])
        """
        return self._client.recall(
            query,
            max_tokens=max_tokens,
            agent_filter=self.agent_id,
        )

    def recall_all(self, query: str) -> List[Dict]:
        """检索所有Agent的记忆 (不限作者)"""
        return self._client.recall(query, max_tokens=4096)

    # ── 写入 (草稿提交) ─────────────────────────────
    def submit_memory(
        self, content: str, *, obsidian_link: str = ''
    ) -> Dict:
        """
        提交记忆草稿 — 经Hermes审核后写入

        Usage:
            result = proxy.submit_memory(
                'SEO研究: heat shrink tubing 搜索量上升15%',
                obsidian_link='[[SEO/2026Q2/keyword_research]]'
            )
        """
        return self._hub.submit_memory(
            self.agent_id, content, obsidian_link=obsidian_link
        )

    # ── 逃生舱 ─────────────────────────────────────
    def emergency_recall(self, query: str) -> List[Dict]:
        """
        逃生舱 — Hermes不可用时的只读查询

        仅用于 Hermes 宕机时的紧急读取，不使用于日常操作
        """
        print(f'[EMERGENCY] {self.agent_id} using escape hatch')
        return self._hub.emergency_recall(query)

    # ── 状态 ───────────────────────────────────────
    def status(self) -> Dict:
        """查看记忆系统状态"""
        return self._hub.get_status()

    def close(self):
        self._client.close()
        self._hub.close()


# ============================================================
# CLI
# ============================================================
def main():
    if len(sys.argv) < 3:
        print('AgentMemoryProxy v1.0')
        print()
        print('Usage: python agent_memory_proxy.py <agent_id> <command>')
        print()
        print('Commands:')
        print('  recall <query>       - 检索记忆')
        print('  submit <content>     - 提交草稿')
        print('  emergency <query>    - 逃生舱查询')
        print('  status               - 查看状态')
        return

    agent_id = sys.argv[1]
    cmd = sys.argv[2].lower()

    proxy = AgentMemoryProxy(agent_id)

    try:
        if cmd == 'recall' and len(sys.argv) > 3:
            q = ' '.join(sys.argv[3:])
            results = proxy.recall(q)
            print(f'{agent_id} recall "{q}" -> {len(results)} results')
            for i, r in enumerate(results):
                mem = r.model_dump() if hasattr(r, 'model_dump') else r
                print(f'  [{i+1}] {mem.get("text","")[:100]}')

        elif cmd == 'submit' and len(sys.argv) > 3:
            content = ' '.join(sys.argv[3:])
            r = proxy.submit_memory(content)
            print(f'{agent_id} submit: {r["status"]}')
            print(f'  {r.get("message","")}')

        elif cmd == 'emergency' and len(sys.argv) > 3:
            q = ' '.join(sys.argv[3:])
            results = proxy.emergency_recall(q)
            print(f'{agent_id} emergency recall: {len(results)} results')

        elif cmd == 'status':
            s = proxy.status()
            print(f'AgentMemoryProxy [{agent_id}]')
            print(f'  Bank: {s.get("bank_id","?")}')
            print(f'  Write: READONLY (submit only)')
            print(f'  Status: {s.get("status","?")}')

        else:
            print(f'Unknown: {cmd}')
    finally:
        proxy.close()


if __name__ == '__main__':
    main()
