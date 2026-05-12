# -*- coding: utf-8 -*-
"""
天团知识多向管道 v3.0 — Check-First + 六管道
==============================================
Hindsight有则直接答，Obsidian有则直接引，都没有才让Notebook去"进货"
货进来之后，既存记忆(Hindsight)又归档(Obsidian)，下次直接能用

六条管道:
  P1: Hindsight → 任务 (记忆检索, MCP recall)
  P2: Obsidian → 任务 (文档检索, search_content)
  P3: Notebook → 任务 (新材料摄入, AI对话提取)
  P4: Notebook → Hindsight (发现写入, retain)
  P5: Notebook → Obsidian (笔记归档, write_to_file)
  P6: Hindsight → Obsidian (记忆沉淀, 每日同步)

设计: 2026-05-12 | Beny决策 | 多向闭环
"""

import sys
import os
import io
import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

HERMES_DIR = Path(__file__).parent
sys.path.insert(0, str(HERMES_DIR))

from hermes_hindsight_client import create_hermes_controller
from hermes_memory_hub import create_tiantuan_hub

# ============================================================
# 配置
# ============================================================

OBSIDIAN_VAULT = Path("E:/Obsidian/天团知识库")
NOTEBOOK_API = "http://localhost:5055/api"
NOTEBOOK_HEALTH = f"{NOTEBOOK_API}/health"

# P1 confidence threshold
HINDSIGHT_CONFIDENCE_THRESHOLD = 0.7
OBSIDIAN_RELEVANCE_THRESHOLD = 1  # 至少1条匹配

# ============================================================
# 核心: Check-First 检索协议
# ============================================================

class KnowledgePipeline:
    """
    天团知识多向管道 v3.0

    检索优先级: Hindsight → Obsidian → Notebook
    回写管道: Notebook → Hindsight + Obsidian
    """

    def __init__(self):
        self._hindsight = create_hermes_controller()
        self._hub = None  # lazy init

    # ═══ P1: Hindsight → 任务 ═══

    def p1_hindsight_search(self, query: str, max_tokens: int = 2048) -> Dict:
        """
        P1: 从 Hindsight 记忆库检索
        先查"做过没有"
        """
        print(f"[P1] Hindsight: '{query[:50]}...'")

        try:
            results = self._hindsight.recall(query, max_tokens=max_tokens)
            memories = []

            for r in results:
                mem = r.model_dump() if hasattr(r, 'model_dump') else r
                text = mem.get("text", "")
                mtype = mem.get("type", "")

                # 自信度评估 (简化版)
                confidence = 0.9 if mtype in ("world", "experience") else 0.5
                if "DECISION" in text or "决策" in text:
                    confidence = 0.95

                memories.append({
                    "id": mem.get("id", "")[:12],
                    "text": text[:200],
                    "type": mtype,
                    "confidence": confidence,
                })

            # 过滤高置信度结果
            high_conf = [m for m in memories if m["confidence"] >= HINDSIGHT_CONFIDENCE_THRESHOLD]

            return {
                "source": "Hindsight",
                "total": len(memories),
                "high_confidence": len(high_conf),
                "sufficient": len(high_conf) >= 1,
                "results": high_conf[:5],
                "cost": 0,
            }

        except Exception as e:
            return {"source": "Hindsight", "error": str(e), "sufficient": False, "cost": 0}

    # ═══ P2: Obsidian → 任务 ═══

    def p2_obsidian_search(self, query: str) -> Dict:
        """
        P2: 从 Obsidian 知识库检索
        再查"有没有相关文档"
        """
        print(f"[P2] Obsidian: '{query[:50]}...'")

        try:
            import subprocess
            # rg (ripgrep) 比 grep 快 10 倍+
            result = subprocess.run(
                ["rg", "-l", "-i", "--max-count", "10", query[:60], str(OBSIDIAN_VAULT)],
                capture_output=True, text=True, timeout=10,
                cwd=str(OBSIDIAN_VAULT),
            )

            if result.returncode == 0 and result.stdout.strip():
                files = [f.strip() for f in result.stdout.split("\n") if f.strip()]
                # 转为相对路径
                rel_files = []
                for f in files[:10]:
                    try:
                        rel_files.append(Path(f).relative_to(OBSIDIAN_VAULT))
                    except ValueError:
                        rel_files.append(Path(f).name)

                return {
                    "source": "Obsidian",
                    "total": len(rel_files),
                    "sufficient": len(rel_files) >= OBSIDIAN_RELEVANCE_THRESHOLD,
                    "files": [str(f) for f in rel_files[:5]],
                    "cost": 0,
                }
            else:
                return {"source": "Obsidian", "total": 0, "sufficient": False, "files": [], "cost": 0}

        except FileNotFoundError:
            # ripgrep 不可用时降级为 Python search
            return self._p2_fallback(query)
        except Exception as e:
            return {"source": "Obsidian", "error": str(e), "sufficient": False, "cost": 0}

    def _p2_fallback(self, query: str) -> Dict:
        """P2 降级方案: Python glob + grep"""
        results = []
        try:
            keywords = query.lower().split()[:5]
            for md_file in OBSIDIAN_VAULT.rglob("*.md"):
                try:
                    content = md_file.read_text(encoding='utf-8', errors='ignore')[:2000]
                    if all(kw in content.lower() for kw in keywords[:2]):
                        results.append(str(md_file.relative_to(OBSIDIAN_VAULT)))
                        if len(results) >= 5:
                            break
                except Exception:
                    continue
        except Exception:
            pass

        return {
            "source": "Obsidian (fallback)",
            "total": len(results),
            "sufficient": len(results) >= OBSIDIAN_RELEVANCE_THRESHOLD,
            "files": results,
            "cost": 0,
        }

    # ═══ P3: Notebook → 任务 (仅当 P1+P2 都无结果) ═══

    def p3_notebook_ingest(self, query: str, materials: List[str] = None) -> Dict:
        """
        P3: Open Notebook 补充摄入
        仅当 Hindsight 和 Obsidian 都没有时才激活
        """
        print(f"[P3] Notebook: '{query[:50]}...'")

        if not self._notebook_available():
            return {"source": "Notebook", "status": "unavailable", "note": "Open Notebook 未运行"}

        # 如果提供了材料，先摄入
        if materials:
            for mat in materials[:5]:
                self._notebook_add_source(mat)

        # AI 对话提取关键发现
        findings = self._notebook_chat(query)

        return {
            "source": "Notebook",
            "status": "ingested",
            "materials": materials or [],
            "findings": findings,
            "cost": "~¥0.01 (DeepSeek V3)",
        }

    def _notebook_available(self) -> bool:
        """检查 Open Notebook 是否在运行"""
        try:
            import urllib.request
            req = urllib.request.Request(NOTEBOOK_HEALTH, method="GET")
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status == 200
        except Exception:
            return False

    def _notebook_add_source(self, filepath: str):
        """向 Open Notebook 添加研究材料"""
        try:
            import urllib.request
            data = json.dumps({"file_path": filepath}).encode('utf-8')
            req = urllib.request.Request(
                f"{NOTEBOOK_API}/sources",
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read())
        except Exception:
            return None

    def _notebook_chat(self, query: str) -> Dict:
        """Open Notebook AI 对话"""
        try:
            import urllib.request
            data = json.dumps({
                "message": query,
                "notebook_id": "tiantuan-research",
            }).encode('utf-8')

            req = urllib.request.Request(
                f"{NOTEBOOK_API}/chat/execute",
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = json.loads(resp.read())
                return {"response": result.get("response", "")[:500]}
        except Exception as e:
            return {"error": str(e)}

    # ═══ 主入口: Check-First 检索 ═══

    def resolve(self, query: str, materials: List[str] = None) -> Dict:
        """
        天团知识检索主入口 — Check-First 协议

        Returns:
            {
                "resolved_by": "Hindsight" | "Obsidian" | "Notebook",
                "pipeline_path": ["P1→P2→P3"],
                "results": {...},
                "total_cost": 0 | "~¥0.01",
                "new_knowledge_stored": bool,
            }
        """
        print(f"\n{'='*50}")
        print(f" 天团知识管道: {query[:40]}...")
        print(f"{'='*50}")

        pipeline_path = []

        # P1: 先查记忆
        p1 = self.p1_hindsight_search(query)
        pipeline_path.append("P1")
        if p1.get("sufficient"):
            print(f"  ✅ P1 命中: {p1['high_confidence']}条高置信记忆")
            return {
                "resolved_by": "Hindsight",
                "pipeline_path": pipeline_path,
                "p1_result": p1,
                "total_cost": 0,
                "new_knowledge_stored": False,
            }

        # P2: 再查知识库
        p2 = self.p2_obsidian_search(query)
        pipeline_path.append("P2")
        if p2.get("sufficient"):
            print(f"  ✅ P2 命中: {p2['total']}个匹配文档")
            return {
                "resolved_by": "Obsidian",
                "pipeline_path": pipeline_path,
                "p1_result": p1,
                "p2_result": p2,
                "total_cost": 0,
                "new_knowledge_stored": False,
            }

        # P3: 最后才进货
        pipeline_path.append("P3")
        p3 = self.p3_notebook_ingest(query, materials)
        print(f"  📥 P3 进货: {'成功' if p3.get('status') == 'ingested' else 'Notebook不可用'}")

        # P4+P5: 新知识回写
        new_stored = False
        if p3.get("status") == "ingested":
            try:
                self.p4_write_to_hindsight(query, p3)
                self.p5_write_to_obsidian(query, p3)
                new_stored = True
            except Exception as e:
                print(f"  ⚠ 回写失败: {e}")

        return {
            "resolved_by": "Notebook",
            "pipeline_path": pipeline_path,
            "p1_result": p1,
            "p2_result": p2,
            "p3_result": p3,
            "total_cost": "~¥0.01",
            "new_knowledge_stored": new_stored,
        }

    # ═══ P4: Notebook → Hindsight ═══

    def p4_write_to_hindsight(self, query: str, p3_result: Dict):
        """将 Notebook 发现写入 Hindsight 记忆"""
        hub = self._get_hub()
        findings = p3_result.get("findings", {})

        response_text = findings.get("response", str(findings)[:200])
        memory_text = (
            f"[NOTEBOOK FINDING] 查询: {query[:80]}\n"
            f"发现: {response_text[:200]}\n"
            f"来源: Open Notebook (P3管道)\n"
        )

        hub.submit_memory("主助手", memory_text)
        hub.close()
        self._hub = None
        print(f"  [P4] → Hindsight 已存")

    # ═══ P5: Notebook → Obsidian ═══

    def p5_write_to_obsidian(self, query: str, p3_result: Dict):
        """将 Notebook 发现归档到 Obsidian"""
        today = datetime.now().strftime("%Y-%m-%d")
        findings = p3_result.get("findings", {})
        response_text = findings.get("response", str(findings)[:300])

        filename = f"Notebook-{today}-{query[:30].replace(' ', '-').replace('/', '-')}.md"
        filepath = OBSIDIAN_VAULT / "Hindsight快照" / filename

        content = f"""---
date: {today}
tags: [notebook, research, auto-archive]
source: Open Notebook (P5管道)
---

# Notebook 研究发现: {query[:60]}

{response_text}

---
> 自动归档: 天团知识管道 v3.0 > P5 Notebook→Obsidian
"""

        filepath.parent.mkdir(parents=True, exist_ok=True)
        filepath.write_text(content, encoding='utf-8')
        print(f"  [P5] → Obsidian: {filepath.name}")

    # ═══ P6: Hindsight → Obsidian (调用现有同步) ═══

    def p6_sync_hindsight_to_obsidian(self):
        """P6: 每日同步 Hindsight → Obsidian"""
        try:
            import subprocess
            result = subprocess.run(
                ["python", str(HERMES_DIR / "hindsight_obsidian_sync.py"), "daily"],
                capture_output=True, text=True, timeout=60,
                cwd=str(HERMES_DIR),
            )
            print(f"  [P6] Hindsight→Obsidian: {'✅' if result.returncode == 0 else '⚠️'}")
            return result.returncode == 0
        except Exception as e:
            print(f"  [P6] 同步失败: {e}")
            return False

    def _get_hub(self):
        if self._hub is None:
            self._hub = create_tiantuan_hub()
        return self._hub

    def close(self):
        if self._hub:
            self._hub.close()
        self._hindsight.close()


# ============================================================
# CLI: 一键检索
# ============================================================

def main():
    pipeline = KnowledgePipeline()

    try:
        if len(sys.argv) < 2:
            print("天团知识多向管道 v3.0")
            print()
            print("用法:")
            print("  python tiantuan_knowledge_pipeline.py resolve <query>  — 智能检索")
            print("  python tiantuan_knowledge_pipeline.py p1 <query>       — 仅查 Hindsight")
            print("  python tiantuan_knowledge_pipeline.py p2 <query>       — 仅查 Obsidian")
            print("  python tiantuan_knowledge_pipeline.py health           — 健康检查")
            return

        cmd = sys.argv[1]
        query = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else ""

        if cmd == "resolve" and query:
            result = pipeline.resolve(query)
            print(f"\n结果: {result['resolved_by']}")
            print(f"路径: {'→'.join(result['pipeline_path'])}")
            print(f"新知识: {'是' if result.get('new_knowledge_stored') else '否'}")

        elif cmd == "p1" and query:
            result = pipeline.p1_hindsight_search(query)
            print(json.dumps(result, ensure_ascii=False, indent=2))

        elif cmd == "p2" and query:
            result = pipeline.p2_obsidian_search(query)
            print(json.dumps(result, ensure_ascii=False, indent=2))

        elif cmd == "health":
            print(f"Hindsight: {'✅' if pipeline.p1_hindsight_search('test').get('total', 0) > 0 else '⚠️'}")
            print(f"Obsidian:  {'✅' if OBSIDIAN_VAULT.exists() else '❌'}")
            print(f"Notebook:  {'✅' if pipeline._notebook_available() else '❌ (未运行)'}")

    finally:
        pipeline.close()


if __name__ == "__main__":
    main()
