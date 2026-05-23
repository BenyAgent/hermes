# -*- coding: utf-8 -*-
"""
天团 SessionStart Hook — 会话启动注入
=====================================
R1: 先建计划再动手 — 提醒复杂任务需先建 todo_write
    注入 Tier 1 渐进式上下文 + 会话恢复

CodeBuddy Hook 规范:
- stdin: JSON {session_id, cwd, ...}
- stdout: JSON {hookSpecificOutput: {hookEventName, additionalContext}}
- exit 0: 成功, stdout 内容注入为额外上下文
"""

import sys
import json
import os
from pathlib import Path
from datetime import datetime

# 尝试加载记忆增强 Tier 1 上下文
HERMES_DIR = Path(os.path.expanduser("~/.codebuddy/hermes"))
sys.path.insert(0, str(HERMES_DIR))

TIANTUAN_PROTOCOL = Path("c:/Users/Beny/CodeBuddy/20260430112424/.tiantuan_protocol.md")


def load_tier1_context() -> str:
    """尝试从记忆增强系统加载 Tier 1"""
    try:
        from tiantuan_memory_enhancer import enhance_session_start
        return enhance_session_start()
    except ImportError:
        pass
    except Exception:
        pass
    return ""


def get_protocol_summary() -> str:
    """返回天团协议核心摘要"""
    return """
═══════════════════════════════════════════
 天团 v3.5 — 执行纪律已激活
═══════════════════════════════════════════

[R1 先建计划] 复杂任务(>5次工具调用)必须先创建 todo_write
[R2 2-操作保存] 每2次搜索/浏览后保存发现到 update_memory
[R3 决策前重读] 文件修改前确认与天团协议一致
[R4 行动后更新] 文件修改后更新 todo_write 进度
[R5 记录错误] 每次失败记入 update_memory
[R6 3-Strike] 同一方案失败3次必须换策略→升级Hermes

监督: Hook(自动) + HermesAgent(审查)
协议: c:/Users/Beny/CodeBuddy/20260430112424/.tiantuan_protocol.md
记忆: .codebuddy/hermes/tiantuan_memory_enhancer.py
═══════════════════════════════════════════
"""


def get_project_hint(cwd: str) -> str:
    """根据当前工作目录提供项目提示"""
    hints = {
        "BenyHYD": "  📦 当前项目: 云鼎 HYD (热缩管) — @HYD 激活 HYDagent",
        "GloHST": "  🌐 当前项目: Glohst 网站 — @GL 激活 GLOagent",
        "Obsidian": "  📝 当前项目: Obsidian 知识库 — @Obsidian 激活 ObsidianAgent",
    }

    for key, hint in hints.items():
        if key.lower() in cwd.lower():
            return hint + "\n"
    return ""


def main():
    try:
        raw = sys.stdin.read()
        cwd = os.getcwd()
        session_id = ""

        if raw.strip():
            data = json.loads(raw)
            cwd = data.get("cwd", cwd)
            session_id = data.get("session_id", "")

        # 组装上下文
        parts = []

        # 1. 核心协议摘要 (R1-R6)
        parts.append(get_protocol_summary())

        # 2. 项目提示
        hint = get_project_hint(cwd)
        if hint:
            parts.append(hint)

        # 3. Tier 1 记忆上下文 (如果可用)
        tier1 = load_tier1_context()
        if tier1:
            parts.append(tier1)

        context = "\n".join(parts)

        output = {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": context,
            }
        }
        print(json.dumps(output, ensure_ascii=False))

    except Exception as e:
        print(json.dumps({"continue": True}))


if __name__ == "__main__":
    main()
