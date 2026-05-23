# -*- coding: utf-8 -*-
"""
天团 PreToolUse Hook — 工具执行前纪律检查
==========================================
R3: 决策前重读协议 — write_to_file/replace_in_file 前确认方案
R6: 绝不重复失败 — 检测同一方案重试次数

CodeBuddy Hook 规范:
- stdin: JSON {session_id, cwd, tool_name, tool_input, ...}
- stdout: JSON {hookSpecificOutput: {hookEventName, additionalContext}}
- exit 0: 成功 | exit 2: 阻止执行
"""

import sys
import json
import os
from pathlib import Path
from datetime import datetime

# 重试计数器文件
RETRY_COUNTER_FILE = Path(os.path.expanduser("~/.codebuddy/hooks/_tiantuan_retry_counter.json"))

# 需要触发协议检查的工具
CHECK_TOOLS = {"write_to_file", "replace_in_file", "task", "execute_command"}

# 收件箱文件 (PostToolUse 会写入, PreToolUse 会读取)
INBOX_FILE = Path(os.path.expanduser("~/.codebuddy/hooks/_tiantuan_inbox.json"))


def load_retry_counter() -> dict:
    """加载重试计数器"""
    if RETRY_COUNTER_FILE.exists():
        try:
            with open(RETRY_COUNTER_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def save_retry_counter(counter: dict):
    """保存重试计数器"""
    RETRY_COUNTER_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(RETRY_COUNTER_FILE, 'w', encoding='utf-8') as f:
        json.dump(counter, f, ensure_ascii=False, indent=2)


def load_inbox() -> list:
    """加载待处理消息"""
    if INBOX_FILE.exists():
        try:
            with open(INBOX_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return []


def check_r3_protocol(tool_name: str, tool_input: dict) -> str:
    """
    R3: 决策前重读协议检查
    在文件写入/Agent创建/命令执行前注入提醒
    """
    checks = []

    if tool_name in ("write_to_file", "replace_in_file"):
        filepath = tool_input.get("filePath", "") or tool_input.get("path", "")
        checks.append(f"  • 正在修改: {filepath}")
        checks.append("  • [R3] 确认: 此修改是否与天团协议一致？")
        checks.append("  • [原§五·7] 确认: 是Beny明确指令？还是自行预判？")

    elif tool_name == "task":
        subagent = tool_input.get("subagent_name", "") or tool_input.get("name", "")
        checks.append(f"  • 正在激活: {subagent}")
        checks.append("  • [R3] 确认: 此Agent是否为协议指定负责方？")
        checks.append("  • [原§五·6] 确认: 未跳级绕过专项Agent？")

    elif tool_name == "execute_command":
        cmd = tool_input.get("command", "")[:80]
        checks.append(f"  • 正在执行: {cmd}...")
        checks.append("  • [R3] 确认: 此命令安全且必要？")

    if not checks:
        return ""

    return "\n[天团纪律检查 R3 — 决策前重读协议]\n" + "\n".join(checks) + "\n"


def check_r6_retry(tool_input: dict) -> str:
    """
    R6: 绝不重复失败
    检测同一操作的重试次数，3次触发升级提醒
    """
    # 构建操作指纹 (文件路径 + 操作类型)
    filepath = tool_input.get("filePath", "") or tool_input.get("path", "")
    if not filepath:
        return ""

    counter = load_retry_counter()
    fingerprint = f"retry:{filepath}"

    count = counter.get(fingerprint, 0) + 1
    counter[fingerprint] = count
    save_retry_counter(counter)

    if count == 2:
        return f"\n[天团纪律检查 R6] ⚠️ 注意: 已对 '{filepath}' 操作 {count} 次。如需第3次，必须换方案！\n"
    elif count >= 3:
        return (
            f"\n[天团纪律检查 R6] ❌ 警报: 已对 '{filepath}' 操作 {count} 次！\n"
            "  3-Strike 协议触发: 必须换不同方案，或升级到 HermesAgent 诊断。\n"
        )
    return ""


def check_inbox() -> str:
    """检查 PostToolUse 留下的收件箱消息"""
    inbox = load_inbox()
    if not inbox:
        return ""

    msgs = []
    for msg in inbox[-2:]:  # 只取最近2条
        msgs.append(f"  • [{msg.get('type', '?')}] {msg.get('content', '')[:100]}")

    return "\n[收件箱提醒]\n" + "\n".join(msgs) + "\n"


def main():
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            print(json.dumps({"continue": True}))
            return

        data = json.loads(raw)
        tool_name = data.get("tool_name", "")

        additional_context = []

        # R3: 仅在写操作/Agent创建/关键命令时触发
        if tool_name in CHECK_TOOLS:
            tool_input = data.get("tool_input", {})
            ctx = check_r3_protocol(tool_name, tool_input)
            if ctx:
                additional_context.append(ctx)

            ctx6 = check_r6_retry(tool_input)
            if ctx6:
                additional_context.append(ctx6)

            ctx_inbox = check_inbox()
            if ctx_inbox:
                additional_context.append(ctx_inbox)

        if additional_context:
            output = {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "additionalContext": "\n".join(additional_context),
                }
            }
        else:
            output = {"continue": True}

        print(json.dumps(output, ensure_ascii=False))

    except Exception as e:
        # Hook 失败不阻塞执行
        print(json.dumps({"continue": True}))


if __name__ == "__main__":
    main()
