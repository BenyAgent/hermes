"""
Hindsight MCP Server — CodeBuddy 原生桥接 v2.1
=============================================
将 Hindsight Cloud (BenyAI Bank) 暴露为 MCP 工具，
CodeBuddy 新窗口自动加载，跨会话/跨设备同步

v2.1 (2026-05-08): 直接调用 Hindsight async API (aretain/arecall/areflect)，彻底消除 event loop 冲突
v2.0 (2026-05-08): asyncio.to_thread 隔离（失败，_run_async 仍冲突）
v1.0 (2026-05-07): 初始版本

运行: python hindsight_mcp_server.py
MCP 配置: 见 .codebuddy/mcp.json
"""

import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from hermes_hindsight_client import (
    create_hermes_controller, create_agent_proxy, HERMES_CONTROLLER_ID
)
from hermes_memory_manager import HermesMemoryManager

from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "hindsight-tiantuan",
    instructions=(
        "天团记忆中枢 MCP v2.1 — Hindsight Cloud (BenyAI Bank) 读写接口。"
        "hermes-boyu-controller 是唯一博导管理员。"
        "recall 全员可用，retain/reflect 仅 Hermes。"
        "v2.1: 直接调用 Hindsight async API，零 event loop 冲突。"
    ),
)

_client = None


def get_client():
    global _client
    if _client is None:
        _client = create_hermes_controller()
    return _client


# ═══════════════════════════════════════════
# MCP Tools v2.1 — 原生 async，直连 Hindsight
# ═══════════════════════════════════════════

@mcp.tool()
async def recall(query: str, max_tokens: int = 2048) -> str:
    """从 Hindsight 天团记忆库检索记忆。"""
    client = get_client()
    results = await client.arecall(query, max_tokens=max_tokens)
    if not results:
        return f"[Hindsight] 未找到关于 '{query}' 的记忆。"

    lines = [f"[Hindsight Recall] 查询: '{query}' → {len(results)} 条结果\n"]
    for i, r in enumerate(results):
        mem = r.model_dump() if hasattr(r, 'model_dump') else r
        text = mem.get('text', '')[:150]
        mtype = mem.get('type', '?')
        mem_id = mem.get('id', '?')[:8]
        lines.append(f"  [{i+1}] [{mtype}] {text}")
        lines.append(f"       id={mem_id} | occurred={mem.get('occurred_start','')[:19]}")
    return '\n'.join(lines)


@mcp.tool()
async def retain(content: str) -> str:
    """将记忆写入 Hindsight 天团记忆库。仅 hermes-boyu-controller 可写入。"""
    client = get_client()
    try:
        result = await client.aretain(content)
        return (
            f"[Hindsight Retain] {result['status']}\n"
            f"  Bank: {result.get('bank_id','BenyAI')}\n"
            f"  Controller: hermes-boyu-controller"
        )
    except PermissionError as e:
        return f"[Hindsight] PERMISSION DENIED: {e}"
    except Exception as e:
        return f"[Hindsight Retain] error\n  Bank: BenyAI\n  Controller: hermes-boyu-controller\n  Error: {e}"


@mcp.tool()
async def reflect(topic: str) -> str:
    """Hindsight 深度反思分析。仅 hermes-boyu-controller 可调用。"""
    client = get_client()
    try:
        result = await client.areflect(topic)
        if result['status'] == 'success':
            await client.aretain(f'[REFLECT][MCP] {result["result"][:300]}')
            return f"[Hindsight Reflect]\n{result['result'][:1000]}"
        return f"[Hindsight] Reflect failed: {result.get('error','')}"
    except PermissionError as e:
        return f"[Hindsight] PERMISSION DENIED: {e}"
    except Exception as e:
        return f"[Hindsight Reflect] error\n  Error: {e}"


@mcp.tool()
async def submit_memory(agent: str, content: str) -> str:
    """Agent 提交记忆草稿，等待 Hermes 审核。所有 Agent 可用。"""
    proxy = create_agent_proxy(agent)
    try:
        result = await proxy.asubmit_draft(content)
        return (
            f"[Hindsight Draft] {result['status']}\n"
            f"  Agent: {agent}\n"
            f"  Draft ID: {result.get('draft_id','?')}\n"
            f"  {result.get('message','')}"
        )
    except Exception as e:
        return f"[Hindsight Draft] error\n  Agent: {agent}\n  Error: {e}"
    finally:
        proxy.close()


@mcp.tool()
async def dashboard() -> str:
    """天团 Agent 记忆仪表盘。"""
    mgr = HermesMemoryManager()
    try:
        d = await mgr.adashboard()
        return json.dumps({
            'total': d['total'],
            'agents': {
                k: {'count': v['count'], 'types': dict(v['types'])}
                for k, v in d['agents'].items()
            },
            'pending_drafts': d['pending_drafts'],
        }, ensure_ascii=False, indent=2)
    finally:
        await mgr.aclose()


@mcp.tool()
async def health() -> str:
    """BenyAI Bank 记忆库健康报告。"""
    mgr = HermesMemoryManager()
    try:
        h = await mgr.ahealth_report()
        return json.dumps(h, ensure_ascii=False, indent=2)
    finally:
        await mgr.aclose()


@mcp.tool()
async def session_context() -> str:
    """新会话启动时加载天团记忆上下文。"""
    from session_bootstrap import bootstrap_session
    result = bootstrap_session()
    return result['context_text']


if __name__ == '__main__':
    mcp.run()
