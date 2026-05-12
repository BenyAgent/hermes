# -*- coding: utf-8 -*-
"""
天团记忆增强系统 v1.0 — "如虎添翼"
====================================
基于 claude-mem 精华（渐进式注入/AI压缩/自动捕获），天团原生实现

核心组件:
- ProgressiveContext: 三层渐进式上下文注入
- SessionDigester:   AI驱动的会话摘要压缩
- AutoCapture:       零手工关键事件自动捕获

设计: 2026-05-12 | Beny决策 | 主助手执行
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Optional

# 添加 hermes 目录到路径
HERMES_DIR = Path(__file__).parent
sys.path.insert(0, str(HERMES_DIR))

from hermes_hindsight_client import create_hermes_controller, create_agent_proxy
from hermes_memory_manager import HermesMemoryManager

# ============================================================
# 配置
# ============================================================

# 硅基流动 API (DeepSeek V3, ¥2/百万token)
# 密钥从环境变量读取 (安全策略: 不硬编码密钥)
SILICONFLOW_KEY = os.environ.get("SILICONFLOW_API_KEY", "")
if not SILICONFLOW_KEY:
    # 回退: 尝试从 models.json 读取 (CodeBuddy 配置)
    _models_json = Path(os.path.expanduser("~/.codebuddy/models.json"))
    if _models_json.exists():
        try:
            with open(_models_json, 'r', encoding='utf-8') as f:
                _models = json.load(f)
            # models.json 结构: {"models": [{"id": "deepseek-ai/DeepSeek-V3", "apiKey": "..."}]}
            for m in _models.get("models", []):
                if "deepseek" in m.get("id", "").lower() or "siliconflow" in m.get("url", "").lower():
                    SILICONFLOW_KEY = m.get("apiKey", "")
                    if SILICONFLOW_KEY:
                        break
        except Exception:
            pass
SILICONFLOW_URL = "https://api.siliconflow.cn/v1/chat/completions"
SILICONFLOW_MODEL = "deepseek-ai/DeepSeek-V3"

# 会话日志目录
SESSION_LOG_DIR = Path("E:/BenyHYD/.session_logs")

# Obsidian 路径
OBSIDIAN_TIANTUAN = Path("E:/Obsidian/天团知识库")
OBSIDIAN_DECISIONS = OBSIDIAN_TIANTUAN / "架构决策"
OBSIDIAN_SNAPSHOTS = OBSIDIAN_TIANTUAN / "Hindsight快照"

# Agent 上下文档案映射
AGENT_CONTEXT_FILES = {
    "HYD": "E:/BenyHYD/.hyd_context.md",
    "GL": "E:/BenyHYD/.glo_context.md",
    "CT": "E:/BenyHYD/.ct_context.md",
    "WM": "E:/BenyHYD/.wm_context.md",
    "Code": "E:/BenyHYD/.code_context.md",
    "Hermes": "E:/BenyHYD/.hermes_context.md",
    "Obsidian": "E:/BenyHYD/.obsidian_context.md",
}

# ============================================================
# 第一部分：渐进式注入 (ProgressiveContext)
# ============================================================

class ProgressiveContext:
    """
    三层渐进式上下文注入器

    Tier 1 (~200 tokens): 上次会话摘要 + 活跃任务 + 关键决策 (sessionstart自动)
    Tier 2 (~500 tokens): 指定Agent的 .context.md (Agent唤醒时注入)
    Tier 3 (按需):       Hindsight语义搜索 + Obsidian快照 (显式MCP调用)
    """

    def __init__(self):
        pass  # 按需连接 Hindsight，不在初始化时建立长连接

    def get_tier1_context(self) -> str:
        """
        Tier 1: 核心摘要 — 每次会话启动自动加载
        轻量级 (~200 tokens)，不占上下文窗口
        """
        lines = []
        lines.append("")
        lines.append("=" * 60)
        lines.append(" 天团记忆增强 v1.0 — 上次会话摘要")
        lines.append(f" 加载时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        lines.append("=" * 60)
        lines.append("")

        # 1. 加载最近关键记忆 (Hindsight)
        try:
            client = create_hermes_controller()
            recent = client.recall("天团 决策 DECISION 任务", max_tokens=1024)
            client.close()

            decisions = []
            active_tasks = []
            for mem in recent:
                text = getattr(mem, 'text', str(mem)) if not isinstance(mem, dict) else mem.get('text', '')
                if 'DECISION' in text or '决策' in text:
                    decisions.append(text[:120])
                if 'TASK_START' in text:
                    active_tasks.append(text[:120])

            if decisions:
                lines.append("[最近决策]")
                for d in decisions[:3]:
                    lines.append(f"  • {d}")
                lines.append("")

            if active_tasks:
                lines.append("[活跃任务]")
                for i, t in enumerate(active_tasks[:5], 1):
                    lines.append(f"  {i}. {t}")
                lines.append("")

        except Exception as e:
            lines.append(f"[记忆加载] ⚠ Hindsight 暂时不可用: {e}")
            lines.append("")

        # 2. 加载上次会话摘要文件
        latest_summary = self._get_latest_session_summary()
        if latest_summary:
            lines.append("[上次会话]")
            lines.append(f"  {latest_summary.get('summary', '无')[:150]}")
            if latest_summary.get('next_actions'):
                lines.append("  后续待办:")
                for action in latest_summary['next_actions'][:3]:
                    lines.append(f"    - {action}")
            lines.append("")

        # 3. 快速提示 (仅首次显示)
        lines.append("[系统] 天团记忆增强 v1.0 已就绪")
        lines.append("")
        lines.append("=" * 60)
        lines.append("")

        return "\n".join(lines)

    def get_tier2_context(self, agent_code: str) -> Optional[str]:
        """
        Tier 2: 领域详情 — Agent唤醒时注入对应 .context.md
        约500 tokens，仅在检测到Agent触发词时加载
        """
        context_file = AGENT_CONTEXT_FILES.get(agent_code)
        if not context_file or not os.path.exists(context_file):
            return None

        try:
            with open(context_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # 只取关键部分，控制 ~500 tokens
            lines = content.split('\n')
            essential = []
            char_count = 0
            for line in lines:
                if char_count > 2000:  # ~500 tokens
                    break
                if line.strip():
                    essential.append(line)
                    char_count += len(line)

            return f"\n[Tier 2: {agent_code}Agent 上下文]\n" + "\n".join(essential) + "\n"

        except Exception:
            return None

    def _get_latest_session_summary(self) -> Optional[Dict]:
        """获取最近一次会话摘要"""
        SESSION_LOG_DIR.mkdir(parents=True, exist_ok=True)
        summaries = sorted(SESSION_LOG_DIR.glob("*_summary.json"), reverse=True)
        if not summaries:
            return None

        try:
            with open(summaries[0], 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return None

    def close(self):
        pass  # 无长连接需要关闭


def enhance_session_start() -> str:
    """
    增强版会话启动：替代 session_bootstrap.py 中旧版 context_text
    返回渐进式 Tier 1 上下文，供新会话注入
    """
    ctx = ProgressiveContext()
    try:
        return ctx.get_tier1_context()
    finally:
        ctx.close()


# ============================================================
# 第二部分：AI压缩 (SessionDigester)
# ============================================================

class SessionDigester:
    """
    AI驱动的会话摘要压缩引擎

    使用硅基流动 DeepSeek V3 将原始会话日志压缩为结构化摘要
    压缩比: ~10:1 | 成本: ¥0.01/次
    """

    def __init__(self, api_key: str = None):
        self.api_key = api_key or SILICONFLOW_KEY
        if not self.api_key:
            raise ValueError(
                "SILICONFLOW_API_KEY 未设置！\n"
                "请设置环境变量: set SILICONFLOW_API_KEY=sk-xxx\n"
                "或在 ~/.codebuddy/models.json 中配置 siliconflow.api_key"
            )
        self.api_url = SILICONFLOW_URL
        self.model = SILICONFLOW_MODEL

    def compress_session(self, events: List[Dict], session_id: str = None) -> Dict:
        """
        压缩整个会话的事件列表 → 结构化摘要

        Args:
            events: 会话事件列表
            session_id: 会话ID，默认自动生成

        Returns:
            结构化摘要 dict
        """
        if session_id is None:
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")

        # 1. 预处理：提取关键事件
        key_events = self._extract_key_events(events)

        # 2. 构建压缩提示词
        prompt = self._build_compression_prompt(key_events, session_id)

        # 3. 调用AI压缩
        summary = self._call_siliconflow(prompt)

        # 4. 补充元数据
        summary["session_id"] = session_id
        summary["timestamp"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        summary["event_count"] = len(events)
        summary["compression_ratio"] = f"~{len(events)}:{1}"

        return summary

    def _extract_key_events(self, events: List[Dict]) -> List[Dict]:
        """滤噪：提取关键事件，去掉重复和无意义操作"""
        key_events = []
        seen_files = set()

        for event in events:
            etype = event.get("type", "")

            # 文件操作：去重
            if etype == "file_operation":
                path = event.get("path", "")
                if path not in seen_files:
                    seen_files.add(path)
                    key_events.append(event)

            # Agent协作：全保留
            elif etype == "agent_collaboration":
                key_events.append(event)

            # 关键决策：全保留
            elif etype == "key_decision":
                key_events.append(event)

            # 手动记忆：保留
            elif etype == "manual_memory":
                key_events.append(event)

            # 命令执行：只保留重要的
            elif etype == "command_execution":
                cmd = event.get("command", "")
                if len(cmd) > 20:  # 长命令通常是重要操作
                    key_events.append(event)

        return key_events

    def _build_compression_prompt(self, events: List[Dict], session_id: str) -> str:
        """构建AI压缩提示词"""
        events_text = json.dumps(events, ensure_ascii=False, indent=2)[:5000]

        return f"""你是天团（tiantuan）的记忆压缩引擎。请将以下CodeBuddy会话日志压缩为结构化JSON摘要。

天团是Beny组建的专项AI Agent团队，包含:
- HermesAgent: 博导/记忆中枢
- HYDAgent: 惠州云鼎热缩管生产管理
- GLOagent: glohst.com网站开发
- ContentAgent: SEO/GEO内容推广
- WMAgent: 网站运维/数据分析
- CodeAgent: 全栈技术兜底
- ObsidianAgent: 知识库归档

会话ID: {session_id}

压缩规则:
1. summary: 一句话概括本会话做了什么 (50字内)
2. key_decisions: Beny/天团做出的关键决策 (数组)
3. agent_activity: 各Agent的活动记录 (对象)
4. files_modified: 修改/创建的文件列表 (数组)
5. concepts: 概念标签如 architecture-decision, bug-fix, refactor, memory-enhancement (数组)
6. tags: 中文标签如 天团,记忆系统,架构升级 (数组)
7. next_actions: 后续待办事项 (数组)
8. 输出严格JSON，无额外文字

原始事件日志:
{events_text}
"""

    def _call_siliconflow(self, prompt: str) -> Dict:
        """调用硅基流动 API"""
        import urllib.request
        import urllib.error

        payload = json.dumps({
            "model": self.model,
            "messages": [
                {"role": "system", "content": "你是一个专业的会话日志压缩引擎。只输出JSON，不输出任何其他内容。"},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3,
            "max_tokens": 800,
            "response_format": {"type": "json_object"},
        }).encode('utf-8')

        req = urllib.request.Request(
            self.api_url,
            data=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
        )

        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = json.loads(resp.read().decode('utf-8'))
                content = result["choices"][0]["message"]["content"]
                return json.loads(content)
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8') if e.fp else str(e)
            raise RuntimeError(f"SiliconFlow API error {e.code}: {error_body}")
        except Exception as e:
            raise RuntimeError(f"压缩失败: {e}")

    def save_summary(self, summary: Dict):
        """保存摘要到会话日志目录"""
        SESSION_LOG_DIR.mkdir(parents=True, exist_ok=True)
        session_id = summary.get("session_id", datetime.now().strftime("%Y%m%d_%H%M%S"))
        path = SESSION_LOG_DIR / f"{session_id}_summary.json"

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)

        return str(path)


# ============================================================
# 第三部分：自动捕获 (AutoCapture)
# ============================================================

class AutoCapture:
    """
    零手工关键事件自动捕获器

    会话中自动记录关键操作（文件修改、Agent协作、决策），
    会话结束时自动压缩并沉淀到Hindsight + Obsidian。
    """

    def __init__(self, session_id: str = None):
        self.session_id = session_id or datetime.now().strftime("%Y%m%d_%H%M%S")
        self.events: List[Dict] = []
        self.start_time = datetime.now(timezone.utc)

    # ── 事件记录 ──

    def on_file_write(self, filepath: str, action: str = "modified"):
        """记录文件操作"""
        self.events.append({
            "type": "file_operation",
            "path": filepath,
            "action": action,
            "time": datetime.now(timezone.utc).isoformat(),
        })

    def on_file_create(self, filepath: str):
        """记录文件创建"""
        self.on_file_write(filepath, "created")

    def on_file_edit(self, filepath: str):
        """记录文件编辑"""
        self.on_file_write(filepath, "edited")

    def on_agent_spawn(self, agent_name: str, task_description: str):
        """记录Agent协作"""
        self.events.append({
            "type": "agent_collaboration",
            "agent": agent_name,
            "task": task_description[:150],
            "time": datetime.now(timezone.utc).isoformat(),
        })

    def on_decision(self, decision_content: str, by: str = "Beny"):
        """记录关键决策"""
        self.events.append({
            "type": "key_decision",
            "content": decision_content[:200],
            "by": by,
            "time": datetime.now(timezone.utc).isoformat(),
        })

    def on_memory_update(self, content: str):
        """记录手动记忆"""
        self.events.append({
            "type": "manual_memory",
            "content": content[:200],
            "time": datetime.now(timezone.utc).isoformat(),
        })

    def on_command(self, cmd: str):
        """记录关键命令"""
        if len(cmd) > 15:  # 过滤太短的无意义命令
            self.events.append({
                "type": "command_execution",
                "command": cmd[:200],
                "time": datetime.now(timezone.utc).isoformat(),
            })

    # ── 持久化 ──

    def save_raw_log(self) -> str:
        """保存原始会话日志"""
        SESSION_LOG_DIR.mkdir(parents=True, exist_ok=True)
        path = SESSION_LOG_DIR / f"{self.session_id}_raw.json"

        log = {
            "session_id": self.session_id,
            "start_time": self.start_time.isoformat(),
            "end_time": datetime.now(timezone.utc).isoformat(),
            "event_count": len(self.events),
            "events": self.events,
        }

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(log, f, ensure_ascii=False, indent=2)

        return str(path)

    def compress_and_store(self, digester: SessionDigester = None) -> Dict:
        """
        会话结束时：压缩 + 多渠道存储

        1. AI压缩为结构化摘要
        2. 写入 Hindsight (云端同步)
        3. 写入 Obsidian (地面真相)
        4. 保存本地JSON副本

        Returns:
            摘要 dict
        """
        if digester is None:
            digester = SessionDigester()

        # 1. AI压缩
        print(f"[记忆增强] 压缩 {len(self.events)} 条会话事件...")
        summary = digester.compress_session(self.events, self.session_id)

        # 2. 保存本地摘要
        summary_path = digester.save_summary(summary)
        print(f"[记忆增强] 摘要已保存: {summary_path}")

        # 3. 写入 Hindsight (通过 HermesMemoryHub)
        try:
            from hermes_memory_hub import create_tiantuan_hub
            hub = create_tiantuan_hub()

            memory_text = (
                f"[SESSION_SUMMARY] {summary.get('summary', '无')}\n"
                f"决策: {'; '.join(summary.get('key_decisions', []))}\n"
                f"概念: {'; '.join(summary.get('concepts', []))}\n"
                f"标签: {'; '.join(summary.get('tags', []))}"
            )

            hub.retain(
                memory_text,
                source_agent="主助手",
                obsidian_link=f"天团知识库/Hindsight快照/{self.session_id}_summary.json",
            )
            print(f"[记忆增强] 已写入 Hindsight (BenyAI Bank)")
            hub.close()
        except Exception as e:
            print(f"[记忆增强] ⚠ Hindsight写入失败: {e}")

        # 4. 关键决策自动写入 Obsidian
        for decision in summary.get("key_decisions", []):
            try:
                self._write_obsidian_decision(decision)
            except Exception as e:
                print(f"[记忆增强] ⚠ Obsidian归档失败: {e}")

        return summary

    def _write_obsidian_decision(self, decision: str):
        """将关键决策写入 Obsidian 架构决策目录"""
        today = datetime.now().strftime("%Y-%m-%d")
        filename = f"{today}-{decision[:30].replace(' ', '-').replace('/', '-')}.md"

        OBSIDIAN_DECISIONS.mkdir(parents=True, exist_ok=True)
        filepath = OBSIDIAN_DECISIONS / filename

        content = f"""---
date: {today}
tags: [天团, 架构决策, 记忆增强]
---

# {decision}

## 来源
- 会话ID: {self.session_id}
- 日期: {today}
- 自动归档: 天团记忆增强 v1.0

## 上下文
此决策在天团会话中自动捕获并归档。
完整会话摘要: [[Hindsight快照/{self.session_id}_summary]]
"""

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

    def get_stats(self) -> Dict:
        """获取捕获统计"""
        return {
            "session_id": self.session_id,
            "duration_minutes": (datetime.now(timezone.utc) - self.start_time).total_seconds() / 60,
            "total_events": len(self.events),
            "file_ops": sum(1 for e in self.events if e["type"] == "file_operation"),
            "agent_spawns": sum(1 for e in self.events if e["type"] == "agent_collaboration"),
            "decisions": sum(1 for e in self.events if e["type"] == "key_decision"),
        }


# ============================================================
# 第四部分：统一入口
# ============================================================

def session_start():
    """
    会话启动入口 — 替代 session_bootstrap.py 的 context_text
    返回 Tier 1 渐进式上下文 (自动注入到新会话)
    """
    return enhance_session_start()


def session_end(events: List[Dict] = None, session_id: str = None):
    """
    会话结束入口 — 压缩 + 沉淀

    Args:
        events: 会话事件列表 (可选，由 AutoCapture 提供)
        session_id: 会话ID (可选，自动生成)

    Returns:
        结构化摘要 dict
    """
    capture = AutoCapture(session_id)

    # 如果有传入事件，直接使用
    if events:
        capture.events = events
    else:
        print("[记忆增强] 无事件传入，仅生成会话摘要")

    digester = SessionDigester()
    summary = capture.compress_and_store(digester)

    # 打印统计
    stats = capture.get_stats()
    print(f"\n{'='*50}")
    print(f" 天团记忆增强 — 会话沉淀完成")
    print(f"{'='*50}")
    print(f" 会话ID:  {stats['session_id']}")
    print(f" 耗时:    {stats['duration_minutes']:.1f} 分钟")
    print(f" 事件数:  {stats['total_events']}")
    print(f"  文件:   {stats['file_ops']}")
    print(f"  Agent:  {stats['agent_spawns']}")
    print(f"  决策:   {stats['decisions']}")
    print(f" 摘要:    {summary.get('summary', '无')[:80]}")
    print(f"{'='*50}\n")

    return summary


# ============================================================
# CLI
# ============================================================

def main():
    if len(sys.argv) < 2:
        print("天团记忆增强系统 v1.0")
        print()
        print("用法:")
        print("  python tiantuan_memory_enhancer.py start    — 会话启动 (Tier 1 上下文)")
        print("  python tiantuan_memory_enhancer.py end      — 会话结束 (压缩+沉淀)")
        print("  python tiantuan_memory_enhancer.py tier2 AGENT — 加载Agent Tier 2 上下文")
        return

    cmd = sys.argv[1].lower()

    if cmd == "start":
        context = session_start()
        print(context)

    elif cmd == "end":
        session_end()

    elif cmd == "tier2" and len(sys.argv) > 2:
        agent = sys.argv[2]
        ctx = ProgressiveContext()
        tier2 = ctx.get_tier2_context(agent)
        ctx.close()
        if tier2:
            print(tier2)
        else:
            print(f"[Tier 2] Agent '{agent}' 上下文未找到")

    else:
        print(f"未知命令: {cmd}")


if __name__ == "__main__":
    main()
