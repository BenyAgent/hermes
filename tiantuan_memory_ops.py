# -*- coding: utf-8 -*-
"""
天团记忆运维系统 v1.0 — G1+G5+G6 合集
======================================
G1: 未知归属记忆分类标注
G5: update_memory 分层加载 (Tier 1 核心 + Tier 2 按需)
G6: 记忆衰减/归档机制 (30天降级 / 90天归档)

设计: 2026-05-12 | 天团审计后补强
"""

import sys
import os
import io
import json
from pathlib import Path
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple

# 修复 Windows 控制台编码
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

HERMES_DIR = Path(__file__).parent
sys.path.insert(0, str(HERMES_DIR))

from hermes_hindsight_client import create_hermes_controller
from hermes_memory_hub import create_tiantuan_hub, TIANTUAN_AGENTS

# ============================================================
# 配置
# ============================================================

DECAY_CONFIG = {
    "active_days": 30,      # 30天内为活跃
    "downgrade_days": 60,   # 60天降级
    "archive_days": 90,     # 90天归档
    "max_memories": 200,    # 记忆数上限 (超过触发清理)
}

# Agent 分类关键词映射 (用于 G1)
AGENT_KEYWORDS = {
    "HYDAgent": [
        "HYD", "云鼎", "热缩管", "ISO13485", "IATF16949",
        "质量管理", "生产管理", "文件编号", "质量手册",
    ],
    "GLOagent": [
        "GLO", "glohst", "GlobalHST", "WordPress", "Elementor",
        "网站开发", "前端", "UX", "UI", "WebP",
    ],
    "ContentAgent": [
        "ContentAgent", "@CT", "SEO", "GEO", "社媒", "内容",
        "LinkedIn", "YouTube", "文章", "关键词",
    ],
    "WMAgent": [
        "WMAgent", "@WM", "运维", "部署", "监控", "CDN",
        "备份", "安全", "Uptime",
    ],
    "CodeAgent": [
        "CodeAgent", "脚本", "Python", "全栈", "自动化",
        "数据处理", "文档生成",
    ],
    "HermesAgent": [
        "HermesAgent", "博导", "审查", "记忆中枢", "reflect",
        "审核", "hermes-boyu",
    ],
    "ObsidianAgent": [
        "ObsidianAgent", "Obsidian", "知识库", "归档",
        "笔记", "Markdown",
    ],
    "BenyAgent": [
        "Beny", "决策", "总裁", "批准", "最高决策",
    ],
}


# ============================================================
# G1: 未知归属记忆分类标注
# ============================================================

class MemoryClassifier:
    """将 agent='unknown' 的记忆按内容模式分类"""

    def __init__(self):
        self._hermes = create_hermes_controller()

    def classify_unknown(self, max_memories: int = 100) -> Dict:
        """
        召回未知归属记忆 → 按关键词分类 → 返回分类报告

        Returns:
            {
                "total_unknown": 98,
                "classified": { "HYDAgent": 15, "GLOagent": 8, ... },
                "still_unknown": 12,
                "classification_map": { "mem_id": "HYDAgent", ... }
            }
        """
        # 1. 召回未知归属记忆
        print("[G1] 召回未知归属记忆...")
        # Hindsight API 不接受空查询，使用通配关键词
        memories = self._hermes.recall("天团 HYD GloHST Beny Hermes CodeAgent Content WMAgent Obsidian", max_tokens=8192)

        unknown_mems = []
        for mem in memories:
            mem_dict = mem.model_dump() if hasattr(mem, 'model_dump') else mem
            agent = mem_dict.get("agent", "unknown")
            if agent == "unknown" or not agent:
                unknown_mems.append(mem_dict)

        print(f"[G1] 未知归属记忆: {len(unknown_mems)} 条 (限制分析 {min(len(unknown_mems), max_memories)} 条)")

        # 2. 分类
        classified = {}
        classification_map = {}
        still_unknown = []

        for mem in unknown_mems[:max_memories]:
            text = mem.get("text", "")
            mem_id = mem.get("id", str(hash(text))[:12])
            matched_agent = self._match_agent(text)

            if matched_agent:
                classified[matched_agent] = classified.get(matched_agent, 0) + 1
                classification_map[mem_id] = matched_agent
            else:
                still_unknown.append({"id": mem_id, "text": text[:80]})

        result = {
            "total_unknown": len(unknown_mems),
            "analyzed": min(len(unknown_mems), max_memories),
            "classified": classified,
            "still_unknown_count": len(still_unknown),
            "still_unknown_samples": still_unknown[:5],
            "classification_map": classification_map,
        }

        # 3. 提交为草稿 (Hermes 审核后正式写入)
        self._submit_classification_report(result)

        return result

    def _match_agent(self, text: str) -> Optional[str]:
        """根据关键词匹配 Agent"""
        scores = {}
        for agent, keywords in AGENT_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw.lower() in text.lower())
            if score > 0:
                scores[agent] = score

        if not scores:
            return None

        # 返回得分最高的 Agent
        return max(scores, key=scores.get)

    def _submit_classification_report(self, result: Dict):
        """提交分类报告到 Hindsight (草稿通道)"""
        try:
            hub = create_tiantuan_hub()
            summary = (
                f"[G1 记忆分类] {result['analyzed']}条未知记忆已自动分类:\n"
                + "\n".join(f"  {a}: {c}条" for a, c in sorted(
                    result['classified'].items(), key=lambda x: -x[1]
                ))
                + f"\n  仍未知: {result['still_unknown_count']}条"
            )
            hub.submit_memory("主助手", summary)
            hub.close()
            print(f"[G1] 分类报告已提交草稿队列")
        except Exception as e:
            print(f"[G1] ⚠ 草稿提交失败: {e}")

    def close(self):
        self._hermes.close()


# ============================================================
# G5: update_memory 分层加载
# ============================================================

class MemoryTierManager:
    """
    将 update_memory 条目分为 Tier 1 (核心) 和 Tier 2 (按需)

    Tier 1: 每次会话必须加载的核心记忆 (天团协议、架构、关键决策)
    Tier 2: 上下文相关的记忆 (具体Agent任务、项目细节)
    """

    # Tier 1 关键词 (这些记忆每次会话都必须加载)
    TIER1_KEYWORDS = [
        "天团", "协议", "架构", "决策", "启动",
        "Hindsight", "记忆系统", "HermesAgent",
        "纪律", "BenyAI", "如虎添翼",
    ]

    def analyze_memories(self, memories: List[Dict]) -> Dict:
        """
        分析现有 update_memory，分为 Tier 1/2

        Returns:
            {
                "tier1": [...],      # 核心记忆
                "tier2": [...],      # 按需记忆
                "tier1_count": N,
                "tier2_count": M,
                "estimated_tokens_tier1": N,  # 估算Token消耗
            }
        """
        tier1 = []
        tier2 = []

        for mem in memories:
            text = mem.get("text", "") if isinstance(mem, dict) else str(mem)
            is_core = any(kw in text for kw in self.TIER1_KEYWORDS)

            if is_core:
                tier1.append(mem)
            else:
                tier2.append(mem)

        return {
            "tier1": tier1,
            "tier2": tier2,
            "tier1_count": len(tier1),
            "tier2_count": len(tier2),
            "estimated_tokens_tier1": sum(len(str(m)) // 4 for m in tier1),
            "estimated_tokens_tier2": sum(len(str(m)) // 4 for m in tier2),
        }

    def get_tier1_context(self, memories: List[Dict]) -> str:
        """提取 Tier 1 核心记忆的文本供注入"""
        analysis = self.analyze_memories(memories)

        lines = ["[天团 Tier 1 核心记忆 — 自动加载]"]
        for i, mem in enumerate(analysis["tier1"][:5], 1):
            text = str(mem)[:120]
            lines.append(f"  {i}. {text}")

        lines.append(f"\n[Tier 2 按需记忆: {analysis['tier2_count']}条 — 关键词触发加载]")
        return "\n".join(lines)

    def recommend_cleanup(self, memories: List[Dict]) -> List[str]:
        """推荐可以归档/合并的记忆"""
        suggestions = []
        analysis = self.analyze_memories(memories)

        if len(memories) > 12:
            suggestions.append(
                f"⚠️ 记忆膨胀: {len(memories)}条 → 建议精简到 ≤12条"
            )

        if analysis["estimated_tokens_tier1"] > 1000:
            suggestions.append(
                f"⚠️ Tier1 Token偏高: {analysis['estimated_tokens_tier1']} → 建议<500"
            )

        # 检测重复
        texts = [str(m) for m in memories]
        for i, t1 in enumerate(texts):
            for j, t2 in enumerate(texts[i+1:], i+1):
                if len(t1) > 30 and len(t2) > 30:
                    similarity = self._text_similarity(t1, t2)
                    if similarity > 0.7:
                        suggestions.append(
                            f"🔗 相似记忆: #{i}≈#{j} (相似度{similarity:.0%}) → 建议合并"
                        )

        return suggestions

    def _text_similarity(self, a: str, b: str) -> float:
        """简单的文本相似度 (Jaccard)"""
        words_a = set(a.lower().split())
        words_b = set(b.lower().split())
        if not words_a or not words_b:
            return 0.0
        return len(words_a & words_b) / len(words_a | words_b)


# ============================================================
# G6: 记忆衰减/归档机制
# ============================================================

class MemoryDecayManager:
    """
    记忆衰减机制:
    - 30天内: 活跃 (ACTIVE)
    - 31-60天: 降级 (DEGRADED) — 降低检索权重
    - 61-90天: 待归档 (CANDIDATE) — 标记为可归档
    - >90天: 归档 (ARCHIVED) — 移入 Obsidian 长期存储
    """

    STATE_FILE = Path(os.path.expanduser("~/.codebuddy/hermes/_memory_decay_state.json"))

    def __init__(self):
        self.state = self._load_state()
        self.now = datetime.now(timezone.utc)

    def _load_state(self) -> Dict:
        if self.STATE_FILE.exists():
            try:
                with open(self.STATE_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "last_decay_check": "",
            "access_log": {},        # {mem_id: last_accessed_iso}
            "decay_status": {},      # {mem_id: "ACTIVE"|"DEGRADED"|"CANDIDATE"|"ARCHIVED"}
            "archive_candidates": [], # 待归档记忆ID列表
        }

    def _save_state(self):
        self.STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        self.state["last_decay_check"] = self.now.isoformat()
        with open(self.STATE_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.state, f, ensure_ascii=False, indent=2)

    def record_access(self, mem_id: str):
        """记录记忆被访问"""
        self.state["access_log"][mem_id] = self.now.isoformat()
        self._save_state()

    def check_decay(self, memories: List[Dict]) -> Dict:
        """
        检查所有记忆的衰减状态

        Returns:
            {
                "active": N,
                "degraded": N,
                "candidates": N,
                "should_archive": [{id, text[:80], days_since_access}, ...],
                "recommendations": [...]
            }
        """
        active = degraded = candidates = 0
        should_archive = []

        for mem in memories:
            mem_dict = mem.model_dump() if hasattr(mem, 'model_dump') else mem
            mem_id = mem_dict.get("id", "")
            created = mem_dict.get("created_at", "")

            # 计算年龄
            age_days = self._calc_age_days(created)
            last_access = self.state["access_log"].get(mem_id, created)
            days_since_access = self._calc_age_days(last_access)

            # 判定衰减状态
            if days_since_access <= DECAY_CONFIG["active_days"]:
                status = "ACTIVE"
                active += 1
            elif days_since_access <= DECAY_CONFIG["downgrade_days"]:
                status = "DEGRADED"
                degraded += 1
            elif days_since_access <= DECAY_CONFIG["archive_days"]:
                status = "CANDIDATE"
                candidates += 1
            else:
                status = "ARCHIVED"
                should_archive.append({
                    "id": mem_id[:12],
                    "text": mem_dict.get("text", "")[:80],
                    "age_days": age_days,
                    "days_since_access": days_since_access,
                })

            self.state["decay_status"][mem_id] = status

        self._save_state()

        recommendations = []
        total = active + degraded + candidates

        if total > DECAY_CONFIG["max_memories"]:
            excess = total - DECAY_CONFIG["max_memories"]
            recommendations.append(
                f"⚠️ 记忆超限: {total}/{DECAY_CONFIG['max_memories']} → 建议归档{excess}条"
            )

        if len(should_archive) > 0:
            recommendations.append(
                f"📦 待归档: {len(should_archive)}条记忆超过{DECAY_CONFIG['archive_days']}天未访问"
            )

        if degraded > active:
            recommendations.append(
                f"⚠️ 衰减警告: 降级记忆({degraded})>活跃记忆({active})"
            )

        return {
            "active": active,
            "degraded": degraded,
            "candidates": candidates,
            "should_archive": should_archive[:10],
            "recommendations": recommendations,
        }

    def execute_archive(self, archive_ids: List[str], dry_run: bool = True) -> Dict:
        """
        执行归档操作
        - dry_run=True: 仅返回归档计划
        - dry_run=False: 实际归档到 Obsidian，从 Hindsight 标记
        """
        plan = {
            "dry_run": dry_run,
            "to_archive": len(archive_ids),
            "archive_ids": archive_ids[:10],
            "obsidian_path": str(Path("E:/Obsidian/天团知识库/Hindsight快照/记忆归档")),
        }

        if not dry_run:
            # 实际归档逻辑 (后续迭代实现)
            for mem_id in archive_ids:
                self.state["decay_status"][mem_id] = "ARCHIVED"
            self._save_state()
            plan["status"] = "archived"
        else:
            plan["status"] = "planned"

        return plan

    def _calc_age_days(self, iso_string: str) -> int:
        """计算 ISO 时间字符串距今多少天"""
        try:
            if not iso_string:
                return 999
            dt = datetime.fromisoformat(iso_string.replace("Z", "+00:00"))
            return max(0, (self.now - dt).days)
        except Exception:
            return 999


# ============================================================
# CLI: 一键运维
# ============================================================

def run_all(memories: List[Dict] = None):
    """
    一键运行 G1+G5+G6

    Args:
        memories: 可选，Hindsight记忆列表。如果不传，自动从Hindsight获取。
    """
    print("=" * 60)
    print(" 天团记忆运维 v1.0 — G1+G5+G6 一键执行")
    print("=" * 60)

    results = {}

    # ── G1: 分类未知记忆 ──
    print("\n[G1] 未知归属记忆分类...")
    classifier = MemoryClassifier()
    try:
        g1_result = classifier.classify_unknown(max_memories=100)
        results["g1"] = g1_result
        print(f"  ✅ 分类完成: {g1_result['classified']}")
        if g1_result['still_unknown_count']:
            print(f"  ⚠️ 仍未知: {g1_result['still_unknown_count']}条")
    except Exception as e:
        print(f"  ❌ G1失败: {e}")
        results["g1"] = {"error": str(e)}
    finally:
        classifier.close()

    # ── G5: 分层分析 ──
    print("\n[G5] update_memory 分层分析...")
    tier_mgr = MemoryTierManager()
    if memories:
        g5_result = tier_mgr.analyze_memories(memories)
        cleanup = tier_mgr.recommend_cleanup(memories)
        g5_result["cleanup_suggestions"] = cleanup
        results["g5"] = g5_result
        print(f"  ✅ Tier1: {g5_result['tier1_count']}条 (~{g5_result['estimated_tokens_tier1']} tokens)")
        print(f"  ✅ Tier2: {g5_result['tier2_count']}条 (~{g5_result['estimated_tokens_tier2']} tokens)")
        for s in cleanup:
            print(f"  {s}")
    else:
        print("  ⚠️ 无记忆数据传入，跳过G5")
        results["g5"] = {"status": "skipped"}

    # ── G6: 衰减检查 ──
    print("\n[G6] 记忆衰减检查...")
    decay_mgr = MemoryDecayManager()
    if memories:
        g6_result = decay_mgr.check_decay(memories)
        results["g6"] = g6_result
        print(f"  ✅ 活跃: {g6_result['active']} | 降级: {g6_result['degraded']} | 候选: {g6_result['candidates']}")
        for r in g6_result['recommendations']:
            print(f"  {r}")
    else:
        results["g6"] = {"status": "skipped"}

    print(f"\n{'='*60}")
    print(" 运维完成")
    print(f"{'='*60}")

    return results


def main():
    if len(sys.argv) < 2:
        print("天团记忆运维 v1.0")
        print()
        print("用法:")
        print("  python tiantuan_memory_ops.py all      — 一键运行 G1+G5+G6")
        print("  python tiantuan_memory_ops.py g1       — 仅分类未知记忆")
        print("  python tiantuan_memory_ops.py g5       — 仅分层分析")
        print("  python tiantuan_memory_ops.py g6       — 仅衰减检查")
        print("  python tiantuan_memory_ops.py archive  — 查看归档计划 (dry-run)")
        return

    cmd = sys.argv[1].lower()

    if cmd == "all":
        run_all()
    elif cmd == "g1":
        c = MemoryClassifier()
        r = c.classify_unknown()
        c.close()
        print(json.dumps(r, ensure_ascii=False, indent=2))
    elif cmd == "g5":
        print("[G5] 需要传入记忆数据，请从 CodeBuddy update_memory 获取")
    elif cmd == "g6":
        dm = MemoryDecayManager()
        r = dm.check_decay([])  # 需要传入记忆列表
        print(json.dumps(r, ensure_ascii=False, indent=2))
    elif cmd == "archive":
        dm = MemoryDecayManager()
        r = dm.execute_archive([], dry_run=True)
        print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
