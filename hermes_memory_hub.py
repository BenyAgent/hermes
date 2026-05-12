"""
HermesMemoryHub v3.0 — 博导记忆中枢
====================================
天团唯一 Hindsight 写入口 + 审核队列

Changelog v3.0:
  - [HARD] 仅 Hermes (controller) 可写入
  - [HARD] 所有写入自动 hermes-boyu-controller 标识
  - [SOFT] 草稿审核: 异步 approve / reject / suggest
  - [SOFT] Obsidian 地面真相自动双链
  - [SOFT] 逃生舱: emergency_recall()
"""

import sys
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).parent))

from hermes_hindsight_client import (
    HermesHindsightClient,
    create_hermes_controller,
    create_agent_proxy,
    AgentContext,
    MemoryStatus,
    HERMES_CONTROLLER_ID,
)

OBSIDIAN_MEMORY_DIR = 'E:/Obsidian/天团知识库/Hindsight记忆同步'
OBSIDIAN_SNAPSHOT_DIR = 'E:/Obsidian/天团知识库/Hindsight快照'

TIANTUAN_AGENTS = {
    'HermesAgent':   '记忆中枢·博导',
    'HYDAgent':      '惠州云鼎·生产管理',
    'GloAgent':      'Glohst·网站开发',
    'ContentAgent':  '内容创作·SEO/GEO',
    'WMAgent':       '网站运维·数据分析',
    'CodeAgent':     '全栈兜底·技术实现',
    'BenyAgent':     '最终决策·审批',
}


class HermesMemoryHub:
    """
    Hermes 博导记忆中枢 v3.0

    架构:
    ┌──────────────────────────────────────────┐
    │  天团其他 Agent                            │
    │    ├─ recall(query)        → 直通 ✅      │
    │    ├─ submit_memory(..)    → 草稿通道 ✅   │
    │    ├─ retain(..)           → 拒绝 ❌      │
    │    └─ reflect(..)          → 拒绝 ❌      │
    │                                           │
    │  Hermes (hermes-boyu-controller)          │
    │    ├─ retain(..)           → 写入 ✅      │
    │    ├─ reflect(..)          → 反思 ✅      │
    │    ├─ approve_draft(..)    → 审核 ✅      │
    │    └─ merge/archive(..)    → 管理 ✅      │
    └──────────────────────────────────────────┘
    """

    def __init__(self):
        self._hermes = create_hermes_controller()  # 唯一 controller 实例

    # ═══ 读取 — 全Agent直通 ═══
    def recall(
        self, query: str, *, agent_filter: str = None, max_tokens: int = 2048
    ) -> List[Dict]:
        """检索记忆 — 全Agent直通，零延迟"""
        return self._hermes.recall(
            query, max_tokens=max_tokens, agent_filter=agent_filter
        )

    def emergency_recall(self, query: str) -> List[Dict]:
        """逃生舱 — Hermes 不可用时的只读查询"""
        return self._hermes.emergency_recall(query)

    # ═══ 写入 — 仅 Hermes ═══
    def retain(
        self, content: str, *,
        source_agent: str = 'HermesAgent',
        obsidian_link: str = '',
        status: MemoryStatus = MemoryStatus.APPROVED,
    ) -> Dict:
        """
        Hermes 代理写入记忆

        Args:
            content: 记忆内容
            source_agent: 原始来源Agent (如果是代理写入，标记真实来源)
            obsidian_link: Obsidian 双链 (可选)
        """
        ctx = AgentContext(agent_id=source_agent, role='member')
        return self._hermes.retain(
            content,
            agent_context=ctx,
            status=status,
            obsidian_link=obsidian_link,
        )

    def reflect(self, topic: str) -> Dict:
        """深度反思 — 仅 Hermes"""
        return self._hermes.reflect(topic)

    # ═══ 草稿审核 ═══
    def submit_memory(
        self, agent_id: str, content: str, *, obsidian_link: str = ''
    ) -> Dict:
        """
        草稿提交 — 全Agent可用
        Agent 提交 → 立即返回确认 → Hermes 后台审核
        """
        ctx = AgentContext(agent_id=agent_id, role='member')
        client = create_agent_proxy(agent_id)

        try:
            result = client.submit_draft(content, agent_context=ctx)
            return result
        finally:
            client.close()

    def review_queue(self) -> List[Dict]:
        """查看审核队列"""
        return self._hermes.review_drafts()

    def approve_draft(self, draft_content: str, source_agent: str) -> Dict:
        """
        Hermes 审核通过草稿
        将 draft → approved，重新写入
        """
        approved_content = (
            f'[APPROVED by {HERMES_CONTROLLER_ID}] {draft_content}'
        )
        return self.retain(
            approved_content,
            source_agent=source_agent,
            status=MemoryStatus.APPROVED,
        )

    def reject_draft(self, draft_id: str, reason: str) -> Dict:
        """Hermes 拒绝草稿"""
        return self.retain(
            f'[REJECTED: {reason}] draft_id={draft_id}',
            source_agent='HermesAgent',
            status=MemoryStatus.REJECTED,
        )

    # ═══ 决策记录 ═══
    def record_decision(self, decision: str, by: str = 'Beny') -> Dict:
        """记录天团重大决策"""
        return self.retain(
            f'[DECISION] {by} 决定: {decision}',
            source_agent=f'{by}Agent',
        )

    # ═══ 任务生命周期 ═══
    def on_task_start(self, agent_id: str, description: str) -> Dict:
        """T0: 任务启动"""
        history = self.recall(description)
        self.retain(
            f'[TASK_START] {agent_id}: {description}',
            source_agent='HermesAgent',
        )
        return {'history_count': len(history)}

    def on_task_complete(self, agent_id: str, result: str) -> Dict:
        """T6: 任务完成"""
        return self.retain(
            f'[TASK_COMPLETE] {agent_id}: {result}',
            source_agent=agent_id,
        )

    # ═══ 管理 ═══
    def get_status(self) -> Dict:
        return self._hermes.get_status()

    def close(self):
        self._hermes.close()


# ============================================================
# 天团Agent统一出口
# ============================================================
def create_tiantuan_hub() -> HermesMemoryHub:
    """天团唯一记忆中枢入口"""
    return HermesMemoryHub()


# ============================================================
# CLI
# ============================================================
def main():
    hub = create_tiantuan_hub()

    if len(sys.argv) < 2:
        print('HermesMemoryHub v3.0 — 博导记忆中枢')
        print()
        print('Commands:')
        print('  recall <query>              - 检索记忆 (全Agent)')
        print('  retain <content>            - 写入记忆 (Hermes)')
        print('  reflect <topic>             - 深度反思 (Hermes)')
        print('  submit <agent> <content>    - 提交草稿 (全Agent)')
        print('  approve <agent> <content>   - 审核通过 (Hermes)')
        print('  review                      - 审核队列 (Hermes)')
        print('  task <agent> <desc>         - 任务启动 (Hermes)')
        print('  done <agent> <result>       - 任务完成 (Hermes)')
        print('  decide <decision>           - 记录决策 (Hermes)')
        print('  status                      - 查看状态')
        return

    cmd = sys.argv[1].lower()

    try:
        if cmd == 'recall' and len(sys.argv) > 2:
            q = ' '.join(sys.argv[2:])
            results = hub.recall(q)
            print(f'Recall: {len(results)} results')
            for i, r in enumerate(results):
                mem = r.model_dump() if hasattr(r, 'model_dump') else r
                text = mem.get('text', '')[:100]
                mtype = mem.get('type', '?')
                print(f'  [{i+1}] [{mtype}] {text}')

        elif cmd == 'retain' and len(sys.argv) > 2:
            content = ' '.join(sys.argv[2:])
            r = hub.retain(content)
            print(f'Retain: {r["status"]} | ctrl={r.get("controller","")}')

        elif cmd == 'reflect' and len(sys.argv) > 2:
            topic = ' '.join(sys.argv[2:])
            r = hub.reflect(topic)
            print(f'Reflect: {r["status"]}')

        elif cmd == 'submit' and len(sys.argv) > 3:
            agent = sys.argv[2]
            content = ' '.join(sys.argv[3:])
            r = hub.submit_memory(agent, content)
            print(f'Submit: {r["status"]}')
            print(f'  {r.get("message","")}')

        elif cmd == 'approve' and len(sys.argv) > 3:
            agent = sys.argv[2]
            content = ' '.join(sys.argv[3:])
            r = hub.approve_draft(content, agent)
            print(f'Approve: {r["status"]}')

        elif cmd == 'review':
            r = hub.review_queue()
            print(f'Review queue: {len(r)} drafts')

        elif cmd == 'task' and len(sys.argv) > 3:
            agent = sys.argv[2]
            desc = ' '.join(sys.argv[3:])
            r = hub.on_task_start(agent, desc)
            print(f'Task start: {agent} | history={r["history_count"]}')

        elif cmd == 'done' and len(sys.argv) > 3:
            agent = sys.argv[2]
            result = ' '.join(sys.argv[3:])
            r = hub.on_task_complete(agent, result)
            print(f'Task done: {r["status"]}')

        elif cmd == 'decide' and len(sys.argv) > 2:
            d = ' '.join(sys.argv[2:])
            r = hub.record_decision(d)
            print(f'Decision: {r["status"]}')

        elif cmd == 'status':
            s = hub.get_status()
            print(f'{"="*50}')
            print(f' Memory Hub v3.0')
            print(f'{"="*50}')
            print(f'  Bank:   {s.get("bank_id","?")}')
            print(f'  Ctrl:   {s.get("controller","?")}')
            print(f'  Write:  {"ENABLED" if s.get("write_enabled") else "READONLY"}')
            print(f'  Status: {s.get("status","?")}')
            print(f'{"="*50}')

        else:
            print(f'Unknown: {cmd}')
    finally:
        hub.close()


if __name__ == '__main__':
    main()
