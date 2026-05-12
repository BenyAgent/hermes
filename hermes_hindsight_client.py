"""
HermesHindsightClient v3.0 — 博导权限锁定版
============================================
Hindsight Cloud 连接封装 — 身份锁定 + 读写分离

Changelog:
v3.0 (2026-05-07): 博导权限绑定
  - [HARD] 写入权锁定: retain/reflect 仅 controller 可调
  - [HARD] 身份标识: 所有写入自动打标 hermes-boyu-controller
  - [SOFT] 读写分离: recall 全Agent直通，零审核延迟
  - [SOFT] 草稿模式: 非controller可 submit_draft()
  - [SOFT] 逃生舱: emergency_recall() 不受审核阻塞
  - 环境变量 HERMES_CONTROLLER_ID 校验
v2.1 (2026-05-07): 同步API修复，事件循环冲突解决
v2.0 (2026-05-07): 密钥环境变量，多Agent命名空间
"""

import sys
import os
import time
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from hindsight_client import Hindsight

# ============================================================
# 配置
# ============================================================
HINDSIGHT_API_KEY = os.environ.get('HINDSIGHT_API_KEY', '')
HINDSIGHT_API_ENDPOINT = os.environ.get(
    'HINDSIGHT_API_ENDPOINT', 'https://api.hindsight.vectorize.io'
)
HERMES_BANK_ID = os.environ.get('HINDSIGHT_BANK_ID', 'BenyAI')
HERMES_CONTROLLER_ID = os.environ.get('HERMES_CONTROLLER_ID', 'hermes-boyu-controller')

MAX_RETRIES = 3
BASE_DELAY = 1.0

# 敏感内容关键词
SENSITIVE_KEYWORDS = [
    '惠州云鼎', 'YunDing', '热缩管', 'heat shrink',
    'glohst.com', 'Globalhst', '东莞云林',
    'ISO13485', 'IATF16949',
]


class MemoryStatus(Enum):
    """记忆状态"""
    DRAFT = 'draft'           # 草稿，待审核
    APPROVED = 'approved'     # Hermes已审核通过
    REJECTED = 'rejected'     # Hermes已拒绝
    ARCHIVED = 'archived'     # 已归档


@dataclass
class AgentContext:
    """Agent 上下文标识"""
    agent_id: str
    role: str = 'member'           # 'controller' | 'member'
    namespace: str = 'benyai_team'
    session_id: str = ''
    task_id: str = ''

    @property
    def is_controller(self) -> bool:
        return self.role == 'controller'

    def to_tags(self) -> List[str]:
        tags = [f'agent:{self.agent_id}', f'ns:{self.namespace}']
        if self.is_controller:
            tags.append(HERMES_CONTROLLER_ID)
            tags.append('role:memory-boyu')
        else:
            tags.append('role:member')
        return tags


# ============================================================
# HermesHindsightClient v3.0
# ============================================================
class HermesHindsightClient:
    """
    Hindsight 客户端 v3.0 — 博导权限锁定

    权限模型:
    ┌──────────────┬──────────┬────────────┐
    │   操作        │ Hermes   │ 其他Agent  │
    ├──────────────┼──────────┼────────────┤
    │ recall()     │   ✅     │    ✅      │  读取不绑定
    │ retain()     │   ✅     │    ❌      │  写入锁定
    │ reflect()    │   ✅     │    ❌      │  反思锁定
    │ submit_draft │   ✅     │    ✅      │  草稿通道
    │ sync_to_obs  │   ✅     │    ✅      │  双向同步
    └──────────────┴──────────┴────────────┘
    """

    def __init__(self, agent_context: Optional[AgentContext] = None):
        if not HINDSIGHT_API_KEY:
            raise ValueError('HINDSIGHT_API_KEY 环境变量未设置！')

        self.client = Hindsight(
            base_url=HINDSIGHT_API_ENDPOINT,
            api_key=HINDSIGHT_API_KEY
        )
        self.bank_id = HERMES_BANK_ID
        self.agent_context = agent_context or AgentContext(
            agent_id='HermesAgent', role='controller'
        )
        self._pending_review: List[Dict] = []

        # 启动时身份报告
        self._report_identity()

    def _report_identity(self):
        """启动时打印身份信息"""
        ctx = self.agent_context
        role_icon = '[博导]' if ctx.is_controller else '[成员]'
        print(f'[Hindsight v3.0] {role_icon} {ctx.agent_id} '
              f'| role={ctx.role} | write={"ENABLED" if ctx.is_controller else "READONLY"}')

    @property
    def is_controller(self) -> bool:
        return self.agent_context.is_controller

    # ── 权限校验 ─────────────────────────────────────
    def _check_write_permission(self, operation: str):
        """写入权限校验 — 硬绑定核心"""
        if not self.is_controller:
            raise PermissionError(
                f'[PERMISSION DENIED] {self.agent_context.agent_id} '
                f'(role={self.agent_context.role}) 无 {operation} 权限！\n'
                f'仅 Hermes (hermes-boyu-controller) 可执行写入操作。\n'
                f'请使用 submit_memory() 提交给 Hermes 审核。'
            )

    # ── 路由 ─────────────────────────────────────────
    def _is_sensitive(self, content: str) -> bool:
        content_lower = content.lower()
        return any(kw.lower() in content_lower for kw in SENSITIVE_KEYWORDS)

    def _route_bank(self, content: str) -> str:
        return self.bank_id

    def _retry(self, func, max_retries=MAX_RETRIES):
        last_error = None
        for attempt in range(max_retries):
            try:
                return func()
            except Exception as e:
                last_error = e
                if attempt < max_retries - 1:
                    delay = min(BASE_DELAY * (2 ** attempt), 10.0)
                    print(f'[Retry {attempt+1}/{max_retries}] {e}, waiting {delay:.1f}s...')
                    time.sleep(delay)
        raise last_error

    # ── 核心操作 ─────────────────────────────────────

    # ═══ 读取操作 — 全Agent直通，不绑定 ═══
    def recall(
        self,
        query: str,
        max_tokens: int = 2048,
        *,
        agent_filter: Optional[str] = None,
        include_drafts: bool = False,
    ) -> List[Dict]:
        """
        检索记忆 — 所有Agent直接调用，零审核延迟

        Args:
            query: 查询字符串
            max_tokens: 返回token限制
            agent_filter: 按Agent过滤
            include_drafts: 是否包含草稿记忆
        """
        bank_id = self._route_bank(query)

        try:
            results = self._retry(
                lambda: self.client.recall(
                    bank_id=bank_id,
                    query=query,
                    max_tokens=max_tokens,
                )
            )

            if agent_filter and results:
                results = [
                    r for r in results
                    if f'agent:{agent_filter}' in str(r)
                ]
            return results

        except Exception as e:
            print(f'[Recall Error] {e}')
            return []

    def emergency_recall(self, query: str) -> List[Dict]:
        """
        逃生舱 — Hermes不可用时的只读查询
        不经过任何权限校验，直连Hindsight
        """
        print(f'[EMERGENCY RECALL] Query: {query[:50]}...')
        return self.recall(query, max_tokens=4096)

    # ═══ 写入操作 — 仅 controller 可调 ═══
    def retain(
        self,
        content: str,
        tags: Optional[List[str]] = None,
        *,
        agent_context: Optional[AgentContext] = None,
        status: MemoryStatus = MemoryStatus.APPROVED,
        obsidian_link: Optional[str] = None,
    ) -> Dict:
        """
        写入记忆 — 仅 Hermes (controller) 可调

        Args:
            content: 记忆内容
            tags: 额外标签
            agent_context: 来源Agent上下文
            status: 记忆状态 (controller写入默认approved)
            obsidian_link: Obsidian笔记双链
        """
        # 🔴 硬绑定1: 写入权限校验
        self._check_write_permission('retain')

        ctx = agent_context or self.agent_context
        all_tags = (tags or []) + ctx.to_tags()
        bank_id = self._route_bank(content)

        # 🔴 硬绑定2: hermes-boyu-controller 身份标识
        enriched = (
            f'[hermes-boyu-controller][{ctx.agent_id}]'
            f'[{datetime.now(timezone.utc).isoformat()}] '
            f'[status:{status.value}] {content}'
        )
        if obsidian_link:
            enriched += f'\n[Obsidian] {obsidian_link}'

        try:
            result = self._retry(
                lambda: self.client.retain(
                    bank_id=bank_id,
                    content=enriched,
                )
            )
            return {
                'status': 'success',
                'result': str(result)[:200],
                'bank_id': bank_id,
                'tags': all_tags,
                'controller': HERMES_CONTROLLER_ID,
                'memory_status': status.value,
            }
        except Exception as e:
            return {'status': 'error', 'error': str(e)}

    def reflect(self, query: str) -> Dict:
        """
        反思推理 — 仅 Hermes (controller) 可调
        """
        self._check_write_permission('reflect')

        bank_id = self._route_bank(query)
        try:
            result = self._retry(
                lambda: self.client.reflect(
                    bank_id=bank_id,
                    query=query,
                )
            )
            return {
                'status': 'success',
                'result': str(result)[:500],
                'bank_id': bank_id,
                'controller': HERMES_CONTROLLER_ID,
            }
        except Exception as e:
            return {'status': 'error', 'error': str(e)}

    # ═══ 草稿通道 — 全Agent可提交，Hermes异步审核 ═══
    def submit_draft(
        self,
        content: str,
        *,
        agent_context: Optional[AgentContext] = None,
        tags: Optional[List[str]] = None,
    ) -> Dict:
        """
        草稿提交 — 所有Agent可用
        立即返回确认，Hermes后台异步审核

        Returns:
            {'status': 'submitted', 'draft_id': ..., 'review_eta': ...}
        """
        ctx = agent_context or self.agent_context
        draft_id = f"draft_{ctx.agent_id}_{int(time.time())}"

        # 直写草稿到Hindsight（标记为draft状态）
        enriched = (
            f'[DRAFT][{ctx.agent_id}][{datetime.now(timezone.utc).isoformat()}] '
            f'[status:draft][pending_review:hermes-boyu-controller] '
            f'[draft_id:{draft_id}] {content}'
        )

        try:
            result = self._retry(
                lambda: self.client.retain(
                    bank_id=self.bank_id,
                    content=enriched,
                )
            )
            return {
                'status': 'submitted',
                'draft_id': draft_id,
                'agent': ctx.agent_id,
                'reviewer': HERMES_CONTROLLER_ID,
                'result': str(result)[:200],
                'message': f'草稿已提交，等待 {HERMES_CONTROLLER_ID} 审核',
            }
        except Exception as e:
            return {'status': 'error', 'error': str(e), 'draft_id': draft_id}

    def review_drafts(self) -> List[Dict]:
        """Hermes 审核草稿队列"""
        if not self.is_controller:
            return []

        # 检索所有草稿
        drafts = self.recall('DRAFT pending_review:hermes-boyu-controller',
                             max_tokens=4096, include_drafts=True)
        return drafts

    # ═══ 状态查询 ═══
    def get_status(self) -> Dict:
        """获取 Bank 状态"""
        try:
            # 使用同步 API 测试连接
            _ = self.client.get_bank_config(bank_id=self.bank_id)
            return {
                'bank_id': self.bank_id,
                'name': 'BenyAI Team Core',
                'status': 'connected',
                'agent': self.agent_context.agent_id,
                'role': self.agent_context.role,
                'controller': HERMES_CONTROLLER_ID,
                'write_enabled': self.is_controller,
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'bank_id': self.bank_id,
                'controller': HERMES_CONTROLLER_ID,
            }

    # ═══ v3.1 Async 方法 — 直接调用 Hindsight async API，避免 event loop 冲突 ═══
    async def aretain(
        self,
        content: str,
        tags: Optional[List[str]] = None,
        *,
        agent_context: Optional[AgentContext] = None,
        status: MemoryStatus = MemoryStatus.APPROVED,
        obsidian_link: Optional[str] = None,
    ) -> Dict:
        """写入记忆 (async) — 直接走 Hindsight.aretain，零 event loop 冲突"""
        self._check_write_permission('retain')

        ctx = agent_context or self.agent_context
        all_tags = (tags or []) + ctx.to_tags()
        bank_id = self._route_bank(content)

        enriched = (
            f'[hermes-boyu-controller][{ctx.agent_id}]'
            f'[{datetime.now(timezone.utc).isoformat()}] '
            f'[status:{status.value}] {content}'
        )
        if obsidian_link:
            enriched += f'\n[Obsidian] {obsidian_link}'

        try:
            result = await self.client.aretain(
                bank_id=bank_id,
                content=enriched,
                tags=all_tags,
            )
            return {
                'status': 'success',
                'result': str(result)[:200],
                'bank_id': bank_id,
                'tags': all_tags,
                'controller': HERMES_CONTROLLER_ID,
                'memory_status': status.value,
            }
        except Exception as e:
            return {'status': 'error', 'error': str(e)}

    async def areflect(self, query: str) -> Dict:
        """反思推理 (async)"""
        self._check_write_permission('reflect')
        bank_id = self._route_bank(query)
        try:
            result = await self.client.areflect(
                bank_id=bank_id,
                query=query,
            )
            return {
                'status': 'success',
                'result': str(result)[:500],
                'bank_id': bank_id,
                'controller': HERMES_CONTROLLER_ID,
            }
        except Exception as e:
            return {'status': 'error', 'error': str(e)}

    async def asubmit_draft(
        self,
        content: str,
        *,
        agent_context: Optional[AgentContext] = None,
        tags: Optional[List[str]] = None,
    ) -> Dict:
        """草稿提交 (async) — 所有 Agent 可用"""
        ctx = agent_context or self.agent_context
        draft_id = f"draft_{ctx.agent_id}_{int(time.time())}"

        enriched = (
            f'[DRAFT][{ctx.agent_id}][{datetime.now(timezone.utc).isoformat()}] '
            f'[status:draft][pending_review:hermes-boyu-controller] '
            f'[draft_id:{draft_id}] {content}'
        )

        try:
            result = await self.client.aretain(
                bank_id=self.bank_id,
                content=enriched,
                tags=(tags or []) + ctx.to_tags(),
            )
            return {
                'status': 'submitted',
                'draft_id': draft_id,
                'agent': ctx.agent_id,
                'reviewer': HERMES_CONTROLLER_ID,
                'result': str(result)[:200],
                'message': f'草稿已提交，等待 {HERMES_CONTROLLER_ID} 审核',
            }
        except Exception as e:
            return {'status': 'error', 'error': str(e), 'draft_id': draft_id}

    async def arecall(
        self,
        query: str,
        max_tokens: int = 2048,
        *,
        agent_filter: Optional[str] = None,
        include_drafts: bool = False,
    ) -> List[Dict]:
        """检索记忆 (async)"""
        bank_id = self._route_bank(query)
        try:
            results = await self.client.arecall(
                bank_id=bank_id,
                query=query,
                max_tokens=max_tokens,
            )
            if agent_filter and results:
                results = [
                    r for r in results
                    if f'agent:{agent_filter}' in str(r)
                ]
            return results
        except Exception as e:
            print(f'[Async Recall Error] {e}')
            return []

    def close(self):
        if hasattr(self.client, 'aclose'):
            try:
                import asyncio
                asyncio.run(self.client.aclose())
            except:
                pass

    async def aclose(self):
        """Async close — 避免 MCP event loop 冲突"""
        if hasattr(self.client, 'aclose'):
            await self.client.aclose()


# ============================================================
# 工厂函数
# ============================================================
def create_hermes_controller(session_id: str = '') -> HermesHindsightClient:
    """
    创建 Hermes 博导客户端 (唯一写入权)
    走硬绑定路径: retain + reflect 可用
    """
    ctx = AgentContext(
        agent_id='HermesAgent',
        role='controller',
        namespace='benyai_team',
        session_id=session_id,
    )
    return HermesHindsightClient(agent_context=ctx)


def create_agent_proxy(agent_id: str, session_id: str = '') -> HermesHindsightClient:
    """
    创建普通 Agent 代理客户端 (只读 + 草稿提交)
    走软保障路径: 只能 recall + submit_draft
    """
    ctx = AgentContext(
        agent_id=agent_id,
        role='member',
        namespace='benyai_team',
        session_id=session_id,
    )
    return HermesHindsightClient(agent_context=ctx)


# ============================================================
# CLI
# ============================================================
def main():
    if len(sys.argv) < 2:
        print('HermesHindsightClient v3.0 — 博导权限锁定版')
        print()
        print('Commands:')
        print('  status [--agent id]         - 查看状态')
        print('  recall <query>              - 检索记忆 (全Agent)')
        print('  retain <content>            - 写入记忆 (仅Controller)')
        print('  reflect <topic>             - 反思推理 (仅Controller)')
        print('  submit <content>            - 提交草稿 (全Agent)')
        print('  drafts                      - 审核草稿 (仅Controller)')
        print()
        print('Options: --agent <id> --role <controller|member>')
        return

    args = sys.argv[1:]
    agent_id = 'HermesAgent'
    role = 'controller'
    parsed = []
    i = 0
    while i < len(args):
        if args[i] == '--agent' and i + 1 < len(args):
            agent_id = args[i + 1]; i += 2
        elif args[i] == '--role' and i + 1 < len(args):
            role = args[i + 1]; i += 2
        else:
            parsed.append(args[i]); i += 1

    cmd = parsed[0].lower() if parsed else 'status'

    if role == 'controller':
        client = create_hermes_controller()
    else:
        client = create_agent_proxy(agent_id)

    try:
        if cmd == 'status':
            s = client.get_status()
            print(f"\n{'='*55}")
            print(f" Hindsight v3.0 — {s.get('agent','?')}")
            print(f"{'='*55}")
            print(f"  Bank:    {s.get('bank_id','?')}")
            print(f"  Role:    {s.get('role','?')}")
            print(f"  Write:   {'ENABLED' if s.get('write_enabled') else 'READONLY'}")
            print(f"  Ctrl:    {s.get('controller','?')}")
            print(f"  Status:  {s.get('status','?')}")
            print(f"{'='*55}\n")

        elif cmd == 'recall' and len(parsed) > 1:
            query = ' '.join(parsed[1:])
            results = client.recall(query)
            print(f'Recall: "{query}" -> {len(results)} results')
            for i, r in enumerate(results):
                mem = r.model_dump() if hasattr(r, 'model_dump') else r
                print(f'  [{i+1}] {mem.get("text","")[:120]}')

        elif cmd == 'retain' and len(parsed) > 1:
            content = ' '.join(parsed[1:])
            try:
                result = client.retain(content)
                print(f'Retain: {result["status"]}')
            except PermissionError as e:
                print(f'[DENIED] {e}')

        elif cmd == 'reflect' and len(parsed) > 1:
            query = ' '.join(parsed[1:])
            try:
                result = client.reflect(query)
                print(f'Reflect: {result["status"]}')
            except PermissionError as e:
                print(f'[DENIED] {e}')

        elif cmd == 'submit' and len(parsed) > 1:
            content = ' '.join(parsed[1:])
            result = client.submit_draft(content)
            print(f'Submit: {result["status"]}')
            print(f'  Draft ID: {result.get("draft_id","?")}')
            print(f'  {result.get("message","")}')

        elif cmd == 'drafts':
            results = client.review_drafts()
            print(f'Drafts: {len(results)} pending review')

        else:
            print(f'Unknown: {cmd}')
    finally:
        client.close()


if __name__ == '__main__':
    main()
