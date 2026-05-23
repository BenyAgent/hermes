# -*- coding: utf-8 -*-
"""
天团 Stop Hook — 任务停止前验证
===============================
R5: 记录所有错误 — 检查是否有未记录的错误
    扫描 todo_write 是否全部完成

CodeBuddy Hook 规范:
- stdin: JSON {session_id, cwd, stop_reason, ...}
- stdout: JSON {decision: "block"|"approve", reason: "...", hookSpecificOutput: {...}}
- exit 0: 允许停止 | exit 2: 阻止停止 (带反馈)
"""

import sys
import json
import os
from pathlib import Path
from datetime import datetime

# 状态文件
STATE_FILE = Path(os.path.expanduser("~/.codebuddy/hooks/_tiantuan_state.json"))


def load_state() -> dict:
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def check_r5_error_log() -> str:
    """
    R5: 记录所有错误
    检查是否有错误发生但未记录
    """
    state = load_state()
    errors = state.get("errors", [])
    if errors:
        unlogged = [e for e in errors if not e.get("logged", False)]
        if unlogged:
            return (
                f"\n[天团纪律检查 R5 — 记录所有错误]\n"
                f"  ⚠️ 发现 {len(unlogged)} 条未记录的错误！\n"
                f"  请在停止前将错误信息通过 update_memory 保存。\n"
            )
    return ""


def check_incomplete_tasks() -> str:
    """
    检查是否有未完成的任务
    从状态文件读取任务列表
    """
    state = load_state()
    tasks = state.get("tasks", [])
    if tasks:
        incomplete = [t for t in tasks if not t.get("done", False)]
        if incomplete:
            task_list = "\n".join(f"  - {t.get('content', '?')[:60]}" for t in incomplete[:5])
            return (
                f"\n[天团纪律检查 — 未完成任务]\n"
                f"  ⚠️ 还有 {len(incomplete)} 个任务未完成:\n"
                f"{task_list}\n"
                f"  请确认这些任务是否确实完成，或继续执行。\n"
            )
    return ""


def main():
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            print(json.dumps({"continue": True}))
            return

        data = json.loads(raw)
        warnings = []

        # R5: 错误日志检查
        r5 = check_r5_error_log()
        if r5:
            warnings.append(r5)

        # 任务完成检查
        tasks = check_incomplete_tasks()
        if tasks:
            warnings.append(tasks)

        if warnings:
            output = {
                "hookSpecificOutput": {
                    "hookEventName": "Stop",
                    "additionalContext": "\n".join(warnings),
                }
            }
            print(json.dumps(output, ensure_ascii=False))
        else:
            print(json.dumps({"continue": True}))

    except Exception as e:
        print(json.dumps({"continue": True}))


if __name__ == "__main__":
    main()
