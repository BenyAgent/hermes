# 天团 CodeBuddy Hooks

> 天团 v3.5 执行纪律强制系统
> 配置入口: `~/.codebuddy/settings.json`

## Hook 列表

| Hook | 事件 | 核心规则 |
|------|------|------|
| `tiantuan_session_start.py` | SessionStart | R1 先建计划 |
| `tiantuan_pre_tool.py` | PreToolUse | R3 决策前重读 + R6 3-Strike |
| `tiantuan_post_tool.py` | PostToolUse | R2 2-操作保存 + R4 行动后更新 |
| `tiantuan_stop.py` | Stop | R5 记录所有错误 |

## 配置参考

在 `~/.codebuddy/settings.json` 的 `hooks` 字段中配置:

```json
"hooks": {
    "SessionStart": [{
        "matcher": "startup",
        "hooks": [{"type": "command", "command": "python <path>/tiantuan_session_start.py", "timeout": 30}]
    }],
    "PreToolUse": [{
        "matcher": "write_to_file|replace_in_file|execute_command|task",
        "hooks": [{"type": "command", "command": "python <path>/tiantuan_pre_tool.py", "timeout": 10}]
    }],
    "PostToolUse": [{
        "matcher": "write_to_file|replace_in_file|web_fetch|web_search|RAG_search",
        "hooks": [{"type": "command", "command": "python <path>/tiantuan_post_tool.py", "timeout": 10}]
    }],
    "Stop": [{
        "hooks": [{"type": "command", "command": "python <path>/tiantuan_stop.py", "timeout": 10}]
    }]
}
```

## R1-R6 纪律覆盖

| 规则 | Hook | 说明 |
|------|:--:|------|
| R1 先建计划 | SessionStart | 复杂任务(>5次工具调用)必须先 todo_write |
| R2 2-操作保存 | PostToolUse | 每2次搜索后提醒 update_memory |
| R3 决策前重读 | PreToolUse | 写文件/建Agent/执行命令前确认协议 |
| R4 行动后更新 | PostToolUse | 文件修改后更新 todo_write |
| R5 记录错误 | Stop | 停止前扫描未记录错误 |
| R6 3-Strike | PreToolUse | 同一文件重试3次触发升级警报 |

## 环境要求

- Python 3.8+
- CodeBuddy IDE (支持 Hooks 事件)
- 无额外 pip 依赖

---

> 天团协议: `.tiantuan_protocol.md`
> 记忆中枢: Hindsight Cloud (BenyAI Bank)
