# -*- coding: utf-8 -*-
"""
天团质量引擎 v1.0 — G8+G9+G12 合集
===================================
G8:  Agent Context 自动同步 — 任务完成后回写 .context.md
G9:  记忆冲突检测 — 新旧决策矛盾自动标记
G12: 记忆质量评分 — 价值评估算法

设计: 2026-05-12 | 天团审计后补强 G8-G12
"""

import sys
import os
import io
import json
import re
from pathlib import Path
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Tuple, Set

# 编码修复
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

HERMES_DIR = Path(__file__).parent
sys.path.insert(0, str(HERMES_DIR))

from hermes_hindsight_client import create_hermes_controller
from hermes_memory_hub import create_tiantuan_hub, TIANTUAN_AGENTS

# ============================================================
# 配置
# ============================================================

AGENT_CONTEXT_FILES = {
    "HYDAgent":      Path("E:/BenyHYD/.hyd_context.md"),
    "GLOagent":      Path("E:/BenyHYD/.glo_context.md"),
    "ContentAgent":  Path("E:/BenyHYD/.ct_context.md"),
    "WMAgent":       Path("E:/BenyHYD/.wm_context.md"),
    "CodeAgent":     Path("E:/BenyHYD/.code_context.md"),
    "HermesAgent":   Path("E:/BenyHYD/.hermes_context.md"),
    "ObsidianAgent": Path("E:/BenyHYD/.obsidian_context.md"),
}

# 冲突检测关键词对
CONFLICT_PATTERNS = [
    (["不配", "拒绝", "不使用"],   ["配置", "启用", "使用"]),
    (["v1.0", "v1"],              ["v2.0", "v2", "v3.0", "v3"]),
    (["不兼容", "不可用"],         ["兼容", "可用"]),
    (["手动", "人工"],             ["自动", "自动化"]),
    (["放弃", "取消", "终止"],     ["启动", "开始", "执行"]),
]


# ============================================================
# G8: Agent Context 自动同步
# ============================================================

class ContextAutoSync:
    """
    任务完成后自动回写 .context.md

    工作流:
    1. 从 Hindsight 拉取该 Agent 的最近记忆
    2. 提取关键任务、决策、文件变更
    3. 追加/更新 .context.md 的"任务日志"和"当前状态"节
    """

    def __init__(self):
        self._hermes = create_hermes_controller()

    def sync_agent(self, agent_name: str, dry_run: bool = True) -> Dict:
        """
        同步指定 Agent 的上下文文件

        Args:
            agent_name: Agent 名称 (如 "HYDAgent")
            dry_run: True=仅预览, False=实际写入

        Returns:
            {agent, context_file, new_entries, tasks_found, dry_run}
        """
        context_file = AGENT_CONTEXT_FILES.get(agent_name)
        if not context_file or not context_file.exists():
            return {"agent": agent_name, "error": f"上下文文件不存在: {context_file}"}

        # 1. 读取现有内容
        with open(context_file, 'r', encoding='utf-8') as f:
            original = f.read()

        # 2. 从 Hindsight 拉取该 Agent 的记忆
        print(f"[G8] 同步 {agent_name} 记忆...")
        memories = self._hermes.recall(
            agent_name.replace("Agent", ""),
            max_tokens=2048
        )

        # 3. 提取关键信息
        tasks = []
        decisions = []
        files_changed = []

        for mem in memories:
            mem_dict = mem.model_dump() if hasattr(mem, 'model_dump') else mem
            text = mem_dict.get("text", "")

            if "TASK" in text or "任务" in text or "完成" in text:
                tasks.append(text[:120])
            if "DECISION" in text or "决策" in text or "决定" in text:
                decisions.append(text[:120])

        # 4. 生成同步内容
        today = datetime.now().strftime("%Y-%m-%d")
        sync_block = f"""
### {today} 自动同步

> 由天团质量引擎 G8 自动生成

| 类型 | 内容 |
|------|------|
"""
        for t in tasks[:5]:
            sync_block += f"| 任务 | {t[:80]} |\n"
        for d in decisions[:3]:
            sync_block += f"| 决策 | {d[:80]} |\n"

        # 5. 更新最后修改日期
        updated = re.sub(
            r'> \*\*最后更新\*\*：[^\n]+',
            f'> **最后更新**：{today} (G8自动同步)',
            original
        )

        # 6. 在"任务日志"节后追加
        if "## " in updated:
            sections = updated.split("\n## ")
            # 在文件末尾追加同步块
            updated = updated.rstrip() + "\n" + sync_block + "\n"

        if not dry_run:
            with open(context_file, 'w', encoding='utf-8') as f:
                f.write(updated)
            print(f"[G8] ✅ {agent_name} → {context_file.name}")

        return {
            "agent": agent_name,
            "context_file": str(context_file),
            "tasks_found": len(tasks),
            "decisions_found": len(decisions),
            "dry_run": dry_run,
            "tasks": tasks[:3],
            "decisions": decisions[:3],
        }

    def sync_all(self, dry_run: bool = True) -> List[Dict]:
        """同步所有 Agent 上下文"""
        results = []
        for agent in AGENT_CONTEXT_FILES:
            try:
                r = self.sync_agent(agent, dry_run=dry_run)
                results.append(r)
            except Exception as e:
                results.append({"agent": agent, "error": str(e)})
        return results

    def close(self):
        self._hermes.close()


# ============================================================
# G9: 记忆冲突检测
# ============================================================

class ConflictDetector:
    """
    检测天团记忆中的矛盾

    方法:
    1. 检索所有标记为 DECISION/world 的记忆
    2. 按主题聚类
    3. 检测同主题下的矛盾陈述
    """

    def __init__(self):
        self._hermes = create_hermes_controller()

    def detect(self, topic: str = "天团 决策 架构 记忆") -> Dict:
        """
        检测指定主题下的记忆冲突

        Returns:
            {
                "conflicts": [{topic, old, new, severity, suggestion}, ...],
                "total_checked": N,
                "conflict_count": M,
            }
        """
        print(f"[G9] 扫描冲突: {topic}")

        # 1. 拉取相关记忆
        memories = self._hermes.recall(topic, max_tokens=4096)

        # 2. 提取决策类记忆
        decisions = []
        for mem in memories:
            mem_dict = mem.model_dump() if hasattr(mem, 'model_dump') else mem
            text = mem_dict.get("text", "")
            mtype = mem_dict.get("type", "")
            occurred = mem_dict.get("occurred", "")

            if mtype in ("world", "experience") or "决策" in text or "DECISION" in text:
                decisions.append({
                    "id": mem_dict.get("id", "")[:12],
                    "text": text[:200],
                    "type": mtype,
                    "date": occurred,
                })

        # 3. 检测冲突
        conflicts = []
        for i, d1 in enumerate(decisions):
            for j, d2 in enumerate(decisions[i+1:], i+1):
                conflict = self._check_pair(d1, d2)
                if conflict:
                    conflicts.append(conflict)

        return {
            "conflicts": conflicts,
            "total_checked": len(decisions),
            "conflict_count": len(conflicts),
        }

    def _check_pair(self, a: Dict, b: Dict) -> Optional[Dict]:
        """检查两条记忆是否矛盾"""
        text_a = a.get("text", "")
        text_b = b.get("text", "")

        # 如果日期相差超过 30 天，可能是版本升级而非冲突
        try:
            date_a = datetime.fromisoformat(a.get("date", "2000-01-01").replace("Z", "+00:00"))
            date_b = datetime.fromisoformat(b.get("date", "2000-01-01").replace("Z", "+00:00"))
            days_apart = abs((date_a - date_b).days)
        except Exception:
            days_apart = 0

        # 检测关键词冲突
        for neg_words, pos_words in CONFLICT_PATTERNS:
            a_neg = any(w in text_a for w in neg_words)
            b_pos = any(w in text_b for w in pos_words)
            a_pos = any(w in text_a for w in pos_words)
            b_neg = any(w in text_b for w in neg_words)

            if (a_neg and b_pos) or (a_pos and b_neg):
                severity = "HIGH" if days_apart < 7 else "MEDIUM" if days_apart < 30 else "LOW"
                return {
                    "topic": f"关键词冲突: {'/'.join(neg_words)} vs {'/'.join(pos_words)}",
                    "memory_a": {"id": a["id"], "text": text_a[:100], "date": a["date"]},
                    "memory_b": {"id": b["id"], "text": text_b[:100], "date": b["date"]},
                    "days_apart": days_apart,
                    "severity": severity,
                    "suggestion": (
                        "可能是版本升级/决策变更，建议人工确认"
                        if days_apart > 7
                        else "时间接近的矛盾，需要立即澄清"
                    ),
                }

        return None

    def close(self):
        self._hermes.close()


# ============================================================
# G12: 记忆质量评分
# ============================================================

class MemoryQualityScorer:
    """
    对每条记忆进行质量评分 (0-100)

    评分维度:
    - 完整性 (0-25): 是否有足够上下文
    - 可操作性 (0-25): 是否能指导行动
    - 唯一性 (0-25): 是否与已有记忆重复
    - 时效性 (0-25): 是否在有效期内
    """

    def score_memory(self, memory: Dict) -> Tuple[int, Dict]:
        """
        评分单条记忆

        Returns:
            (总分, {完整性, 可操作性, 唯一性, 时效性, 等级})
        """
        text = memory.get("text", "") if isinstance(memory, dict) else str(memory)
        mtype = memory.get("type", "observation") if isinstance(memory, dict) else "observation"
        occurred = memory.get("occurred", "") if isinstance(memory, dict) else ""
        agent = memory.get("agent", "unknown") if isinstance(memory, dict) else "unknown"

        # 1. 完整性 (0-25): 长度 + 结构化
        completeness = min(25, len(text) // 4)  # ~100 chars = 25分

        # 2. 可操作性 (0-25): 类型权重
        type_scores = {"world": 25, "experience": 20, "observation": 10}
        actionability = type_scores.get(mtype, 10)

        # 3. 唯一性 (0-25): Agent 归属
        uniqueness = 20 if agent != "unknown" else 5

        # 4. 时效性 (0-25): 年龄
        try:
            if occurred:
                dt = datetime.fromisoformat(occurred.replace("Z", "+00:00"))
                age_days = (datetime.now(timezone.utc) - dt).days
                freshness = max(0, 25 - age_days)  # 每天扣1分
            else:
                freshness = 10
        except Exception:
            freshness = 10

        total = completeness + actionability + uniqueness + freshness
        grade = "S" if total >= 90 else "A" if total >= 75 else "B" if total >= 60 else "C" if total >= 40 else "D"

        return total, {
            "completeness": completeness,
            "actionability": actionability,
            "uniqueness": uniqueness,
            "freshness": freshness,
            "grade": grade,
        }

    def score_batch(self, memories: List[Dict]) -> Dict:
        """批量评分"""
        scores = []
        grades = {"S": 0, "A": 0, "B": 0, "C": 0, "D": 0}

        for mem in memories:
            total, detail = self.score_memory(mem)
            grades[detail["grade"]] += 1
            scores.append({
                "id": mem.get("id", "")[:12] if isinstance(mem, dict) else "?",
                "text": (mem.get("text", "") if isinstance(mem, dict) else str(mem))[:60],
                "score": total,
                **detail,
            })

        avg_score = sum(s["score"] for s in scores) / max(len(scores), 1)

        return {
            "total_memories": len(scores),
            "average_score": round(avg_score, 1),
            "grade_distribution": grades,
            "top_5": sorted(scores, key=lambda x: -x["score"])[:5],
            "bottom_5": sorted(scores, key=lambda x: x["score"])[:5],
        }


# ============================================================
# CLI: 一键质量扫描
# ============================================================

def run_quality_scan():
    """G8+G9+G12 一键扫描"""
    print("=" * 60)
    print(" 天团质量引擎 v1.0 — G8+G9+G12")
    print("=" * 60)

    # G8: Context 同步 (dry-run)
    print("\n[G8] Agent Context 自动同步 (预览)...")
    sync = ContextAutoSync()
    g8_results = sync.sync_all(dry_run=True)
    sync.close()

    synced = [r for r in g8_results if "error" not in r]
    errors = [r for r in g8_results if "error" in r]
    print(f"  就绪: {len(synced)} | 跳过: {len(errors)}")
    for r in synced[:3]:
        print(f"  {r['agent']}: {r['tasks_found']}任务, {r['decisions_found']}决策")

    # G9: 冲突检测
    print("\n[G9] 记忆冲突检测...")
    detector = ConflictDetector()
    g9_result = detector.detect()
    detector.close()

    print(f"  检测: {g9_result['total_checked']}条 | 冲突: {g9_result['conflict_count']}处")
    for c in g9_result["conflicts"][:3]:
        print(f"  [{c['severity']}] {c['topic'][:60]}")

    # G12: 质量评分 (示例)
    print("\n[G12] 记忆质量评分...")
    scorer = MemoryQualityScorer()
    # 从 Hindsight 拉取样例记忆
    client = create_hermes_controller()
    sample = client.recall("天团", max_tokens=2048)
    client.close()

    sample_dicts = []
    for mem in sample:
        sample_dicts.append(
            mem.model_dump() if hasattr(mem, 'model_dump') else mem
        )

    g12_result = scorer.score_batch(sample_dicts)
    print(f"  评分: {g12_result['total_memories']}条 | 均分: {g12_result['average_score']}")
    print(f"  等级: S={g12_result['grade_distribution']['S']} "
          f"A={g12_result['grade_distribution']['A']} "
          f"B={g12_result['grade_distribution']['B']} "
          f"C={g12_result['grade_distribution']['C']} "
          f"D={g12_result['grade_distribution']['D']}")
    print(f"  Top1: [{g12_result['top_5'][0]['grade']}] {g12_result['top_5'][0]['text'][:50]}")

    return {
        "g8": g8_results,
        "g9": g9_result,
        "g12": g12_result,
    }


def main():
    if len(sys.argv) < 2:
        print("天团质量引擎 v1.0")
        print()
        print("用法:")
        print("  python tiantuan_quality_engine.py scan    — 一键 G8+G9+G12")
        print("  python tiantuan_quality_engine.py g8      — 仅 Context 同步")
        print("  python tiantuan_quality_engine.py g9      — 仅冲突检测")
        print("  python tiantuan_quality_engine.py g12     — 仅质量评分")
        print("  python tiantuan_quality_engine.py sync    — G8 实际写入 (非 dry-run)")
        return

    cmd = sys.argv[1].lower()

    if cmd == "scan":
        run_quality_scan()
    elif cmd == "g8":
        sync = ContextAutoSync()
        results = sync.sync_all(dry_run=True)
        sync.close()
        print(json.dumps(results, ensure_ascii=False, indent=2))
    elif cmd == "sync":
        sync = ContextAutoSync()
        results = sync.sync_all(dry_run=False)
        sync.close()
        print(json.dumps(results, ensure_ascii=False, indent=2))
    elif cmd == "g9":
        detector = ConflictDetector()
        result = detector.detect()
        detector.close()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif cmd == "g12":
        scorer = MemoryQualityScorer()
        client = create_hermes_controller()
        sample = client.recall("天团", max_tokens=2048)
        client.close()
        sample_dicts = [m.model_dump() if hasattr(m, 'model_dump') else m for m in sample]
        result = scorer.score_batch(sample_dicts)
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
