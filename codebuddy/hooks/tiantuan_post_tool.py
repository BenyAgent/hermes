# -*- coding: utf-8 -*-
"""
天团 PostToolUse Hook — 工具执行后提醒
======================================
R2: 2-操作保存规则 — 每2次 web_fetch/web_search 后提醒保存发现
R4: 行动后更新进度 — 每次 write_to_file/replace_in_file 后提醒更新 todo

CodeBuddy Hook 规范:
- stdin: JSON {session_id, cwd, tool_name, tool_input, tool_output, ...}
- stdout: JSON {hookSpecificOutput: {hookEventName, additionalContext}}
- exit 0: 成功
"""

import sys
import json
import os
from pathlib import Path
from datetime import datetime

# 操作计数器文件
COUNTER_FILE = Path(os.path.expanduser("~/.codebuddy/hooks/_tiantuan_op_counter.json"))

# 收件箱 (传给下一次 PreToolUse)
INBOX_FILE = Path(os.path.expanduser("~/.codebuddy/hooks/_tiantuan_inbox.json"))


def load_counter() -> dict:
    if COUNTER_FILE.exists():
        try:
            with open(COUNTER_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {"search_count": 0, "last_reset": "", "write_count": 0}


def save_counter(counter: dict):
    COUNTER_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(COUNTER_FILE, 'w', encoding='utf-8') as f:
        json.dump(counter, f, ensure_ascii=False, indent=2)


def save_inbox(messages: list):
    INBOX_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(INBOX_FILE, 'w', encoding='utf-8') as f:
        json.dump(messages, f, ensure_ascii=False, indent=2)


def check_r2_search_save(tool_name: str, counter: dict) -> str:
    """
    R2: 2-操作保存规则
    每2次 web_fetch/web_search 后提醒 update_memory
    """
    SEARCH_TOOLS = {"web_fetch", "web_search", "RAG_search"}

    if tool_name in SEARCH_TOOLS:
        counter["search_count"] = counter.get("search_count", 0) + 1
        counter["last_reset"] = datetime.now().isoformat()
        save_counter(counter)

        count = counter["search_count"]
        if count >= 2:
            # 到达2次，提醒保存发现
            counter["search_count"] = 0  # 重置计数
            save_counter(counter)
            return (
                "\n[天团纪律检查 R2 — 2-操作保存规则]\n"
                f"  ⚠️ 已执行 {count} 次搜索/浏览操作！\n"
                "  请立即将关键发现通过 update_memory 保存。\n"
                "  格式: update_memory(title='发现主题', knowledge='发现内容')\n"
            )

    return ""


def check_r4_progress_update(tool_name: str, tool_input: dict, counter: dict) -> str:
    """
    R4: 行动后更新进度
    每次文件修改后提醒更新 todo_write
    重大变更时提醒更新重生包
    """
    if tool_name in ("write_to_file", "replace_in_file"):
        filepath = tool_input.get("filePath", "") or tool_input.get("path", "")
        counter["write_count"] = counter.get("write_count", 0) + 1
        save_counter(counter)

        count = counter["write_count"]

        # 重大变更检测 (引擎/协议/管道文件)
        rebirth_triggers = ["tiantuan_", "TIANTUAN_", ".tiantuan_protocol", "settings.json", "docker-compose"]
        is_major = any(t in filepath for t in rebirth_triggers)

        messages = []
        if count % 3 == 0:
            messages.append(
                "\n[天团纪律检查 R4 — 行动后更新进度]\n"
                f"  ⚠️ 已执行 {count} 次文件修改。\n"
                "  请更新 todo_write 标记已完成任务。\n"
            )
        if is_major and count >= 5:
            messages.append(
                "\n[天团重生提醒]\n"
                "  📦 检测到核心文件变更。建议更新重生包:\n"
                "  python tiantuan_rebirth.py pack\n"
            )

        return "".join(messages)

    return ""


def main():
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            print(json.dumps({"continue": True}))
            return

        data = json.loads(raw)
        tool_name = data.get("tool_name", "")
        tool_input = data.get("tool_input", {})

        counter = load_counter()
        additional_context = []

        # R2: 搜索计数
        ctx2 = check_r2_search_save(tool_name, counter)
        if ctx2:
            additional_context.append(ctx2)

        # R4: 写操作计数
        ctx4 = check_r4_progress_update(tool_name, tool_input, counter)
        if ctx4:
            additional_context.append(ctx4)

        if additional_context:
            output = {
                "hookSpecificOutput": {
                    "hookEventName": "PostToolUse",
                    "additionalContext": "\n".join(additional_context),
                }
            }
            print(json.dumps(output, ensure_ascii=False))
        else:
            print(json.dumps({"continue": True}))

    except Exception as e:
        print(json.dumps({"continue": True}))


if __name__ == "__main__":
    main()
