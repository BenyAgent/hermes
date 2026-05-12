# -*- coding: utf-8 -*-
"""
天团审查引擎 v2.0 — HermesAgent 能力增强
==========================================
融合 requesting-code-review + awesome-skill 语言指南

新增能力:
- Cold-Context Review (审查者不接触会话历史)
- 红线规则 (Critical禁止跳过/Important禁止搁置)
- 语言专项检查清单 (Python/JS/TS)
- 子任务后自动触发审查
- 结构化输出模板

设计: 2026-05-12 | Beny决策 | 基于 Superpowers + awesome-skills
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

# ============================================================
# 第一部分: 红线规则 (Red Lines)
# ============================================================

RED_LINES = {
    "never_skip": {
        "rule": "绝对不因'很简单'而跳过审查",
        "violation": "跳过审查 = 代码未验证 = 不可合并",
        "source": "requesting-code-review",
    },
    "never_ignore_critical": {
        "rule": "Critical级别问题必须立即修复，不得继续前进",
        "violation": "带着Critical问题继续 = 技术债务累积",
        "source": "requesting-code-review",
    },
    "never_proceed_with_important": {
        "rule": "Important问题必须在下一步之前修复",
        "violation": "搁置Important = 质量门槛降低",
        "source": "requesting-code-review",
    },
    "never_argue_valid_feedback": {
        "rule": "对有效的技术反馈进行无意义争论 = 禁止",
        "violation": "无意义争论 = 浪费时间 + 破坏协作",
        "exception": "可用技术理由反驳，展示证明代码/测试，或请求澄清",
        "source": "requesting-code-review",
    },
    "review_after_each_task": {
        "rule": "子任务完成后必须审查 (不仅是Beny指令)",
        "violation": "不审查直接继续 = 问题累积到后期更难修复",
        "threshold": "代码≥20行或新文件 → 自动触发审查",
        "source": "天团升级 (借鉴 Superpowers)",
    },
}

# ============================================================
# 第二部分: 语言专项检查清单
# ============================================================

PYTHON_CHECKLIST = """
## Python 审查清单

**类型安全与正确性:**
- [ ] 所有函数有类型注解 (PEP 484)?
- [ ] 可变默认参数已避免 (def f(x=[]) → def f(x=None))?
- [ ] 异常处理具体 (except Exception → except ValueError)?
- [ ] 上下文管理器正确使用 (with open/with lock)?
- [ ] 生成器/迭代器未重复消费?

**性能与内存:**
- [ ] 大列表用生成器而非 list comprehension (yield)?
- [ ] 循环内无重复计算?
- [ ] 字符串拼接用 join() 而非 +=?
- [ ] 字典查找用 .get() 而非 try/except KeyError?

**安全:**
- [ ] 无 eval()/exec() 除非绝对必要?
- [ ] 文件路径使用 pathlib 而非字符串拼接?
- [ ] subprocess 使用 shell=False?
- [ ] pickle 只处理受信数据?
- [ ] API密钥不硬编码?

**可维护性:**
- [ ] 函数 < 50 行? 类 < 300 行?
- [ ] 魔法数字有命名常量?
- [ ] 模块级代码在 if __name__ == '__main__' 中?
- [ ] docstring 对公共API完整?
"""

JAVASCRIPT_CHECKLIST = """
## JavaScript/TypeScript 审查清单

**类型安全:**
- [ ] TypeScript strict mode 开启?
- [ ] 无 any 类型 (除非绝对必要且有注释)?
- [ ] 可选链 (?.) 和空值合并 (??) 使用正确?
- [ ] Promise 有 .catch() 或 try/catch?

**React/Vue:**
- [ ] 无直接 DOM 操作 (不用 document.querySelector)?
- [ ] useEffect/useMemo/useCallback 依赖数组正确?
- [ ] key prop 使用唯一ID而非 index?
- [ ] 无在 render 中创建新对象/函数?
- [ ] 组件职责单一?

**性能:**
- [ ] 大列表使用虚拟滚动?
- [ ] 图片懒加载?
- [ ] debounce/throttle 应用于频繁事件?
- [ ] 无内存泄漏 (清理 timer/listener)?

**安全:**
- [ ] 无 innerHTML/dangerouslySetInnerHTML (或已消毒)?
- [ ] 用户输入验证 (前端+后端)?
- [ ] CSRF token 保护?
- [ ] 敏感数据不存 localStorage?

**可维护性:**
- [ ] ESLint/Prettier 配置?
- [ ] 无 console.log 残留?
- [ ] 魔法字符串提取为常量?
- [ ] 组件拆分合理?
"""

GENERAL_CHECKLIST = """
## 通用代码质量审查清单

**架构与设计:**
- [ ] 是否遵循了天团协议 §五 的调度纪律?
- [ ] 代码是否100%复刻Beny已确认的方案? (§五·7 三个不要)
- [ ] 是否有预判需求/预埋功能/揣摩意图?
- [ ] 文件放置是否符合项目目录约定?

**错误处理:**
- [ ] 所有外部调用有超时/重试?
- [ ] 错误信息对用户有意义?
- [ ] 关键操作有日志记录?

**测试:**
- [ ] 核心逻辑有测试覆盖?
- [ ] 边界条件已测试?
- [ ] 测试实际验证行为而非mock实现?

**文档:**
- [ ] 复杂逻辑有注释解释WHY而非WHAT?
- [ ] API/公共函数有文档?
- [ ] README/相关文档已更新?

**安全基线:**
- [ ] 文件路径无注入风险?
- [ ] 敏感信息不过日志?
- [ ] 第三方依赖版本已知?
"""

LANGUAGE_GUIDES = {
    "python": PYTHON_CHECKLIST,
    "javascript": JAVASCRIPT_CHECKLIST,
    "typescript": JAVASCRIPT_CHECKLIST,
    "general": GENERAL_CHECKLIST,
    "py": PYTHON_CHECKLIST,
    "js": JAVASCRIPT_CHECKLIST,
    "ts": JAVASCRIPT_CHECKLIST,
    "tsx": JAVASCRIPT_CHECKLIST,
    "jsx": JAVASCRIPT_CHECKLIST,
}


# ============================================================
# 第三部分: Cold-Context Review 模板
# ============================================================

COLD_CONTEXT_TEMPLATE = """# Cold-Context Code Review

> 审查者未接触会话历史，仅基于代码产出评估

## 1. What Was Built

{description}

## 2. Requirements / Plan

{plan_reference}

## 3. Review Scope

**Files Changed:** {files_changed}
**Lines Changed:** {lines_changed}
**Language:** {language}

## 4. Review Checklist

{language_checklist}

## 5. Review Output

### Strengths
{strengths}

### Issues

#### Critical (Must Fix Before Proceeding)
{critical_issues}

#### Important (Fix Before Next Task)
{important_issues}

#### Minor (Note for Later)
{minor_issues}

### Recommendations
{recommendations}

### Assessment

**Verdict:** {verdict}
**Reasoning:** {reasoning}
**Reviewer:** HermesAgent (天团博导 v2.0)
**Timestamp:** {timestamp}
"""


# ============================================================
# 第四部分: 自动触发规则
# ============================================================

class ReviewTrigger:
    """审查自动触发判断"""

    @staticmethod
    def should_review(
        lines_changed: int,
        is_new_file: bool,
        file_ext: str,
        task_completed: bool = False,
        beny_requested: bool = False,
    ) -> Tuple[bool, str, str]:
        """
        判断是否触发审查

        Returns:
            (是否触发, 触发原因, 审查级别)
        """
        # Beny 指令 → 强制激活
        if beny_requested:
            return True, "Beny指令", "FULL"

        # 子任务完成 + 代码≥20行 → 自动触发
        if task_completed and lines_changed >= 20:
            return True, "子任务完成 (≥20行)", "STANDARD"

        # 新文件 → 自动触发
        if is_new_file:
            return True, "新文件创建", "STANDARD"

        # 代码≥200行 → 完整审查
        if lines_changed >= 200:
            return True, "代码量≥200行", "FULL"

        # 代码 50-200行 → 轻度审查
        if lines_changed >= 50:
            return True, "代码量50-200行", "LIGHT"

        # 代码<20行 → 仅检查红线
        if lines_changed >= 10:
            return True, "小改动", "RED_LINE_ONLY"

        return False, "低于阈值", "SKIP"


# ============================================================
# 第五部分: 语言检测
# ============================================================

class LanguageDetector:
    """检测文件语言以加载对应清单"""

    EXT_MAP = {
        ".py": "python", ".pyx": "python",
        ".js": "javascript", ".mjs": "javascript",
        ".ts": "typescript", ".tsx": "typescript",
        ".jsx": "javascript",
        ".html": "general", ".css": "general",
        ".json": "general", ".yaml": "general", ".yml": "general",
        ".md": "general", ".toml": "general",
        ".sh": "general", ".bat": "general", ".ps1": "general",
    }

    @classmethod
    def detect(cls, filepath: str) -> str:
        ext = Path(filepath).suffix.lower()
        return cls.EXT_MAP.get(ext, "general")

    @classmethod
    def get_checklist(cls, filepath: str) -> str:
        lang = cls.detect(filepath)
        return LANGUAGE_GUIDES.get(lang, GENERAL_CHECKLIST)


# ============================================================
# 第六部分: 审查报告生成器
# ============================================================

class ReviewReport:
    """生成结构化审查报告"""

    def __init__(self, files: List[str], description: str, plan: str = ""):
        self.files = files
        self.description = description
        self.plan = plan
        self.timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def generate_template(self) -> str:
        """生成 Cold-Context 审查模板"""
        languages = set(LanguageDetector.detect(f) for f in self.files)
        primary_lang = max(languages, key=lambda l: sum(1 for f in self.files if LanguageDetector.detect(f) == l))

        checklist = LANGUAGE_GUIDES.get(primary_lang, GENERAL_CHECKLIST)
        files_str = "\n".join(f"- `{f}`" for f in self.files[:10])

        return COLD_CONTEXT_TEMPLATE.format(
            description=self.description,
            plan_reference=self.plan or "无外部计划文档 (天团协议 §五·7 适用)",
            files_changed=files_str,
            lines_changed="待计算",
            language=primary_lang,
            language_checklist=checklist,
            strengths="待审查后填写",
            critical_issues="无",
            important_issues="待审查",
            minor_issues="待审查",
            recommendations="待审查",
            verdict="待审查",
            reasoning="待审查",
            timestamp=self.timestamp,
        )

    def format_issue(self, severity: str, filepath: str, line: str,
                     issue: str, why: str, fix: str = "") -> str:
        """格式化单个问题"""
        parts = [f"**{severity}** | `{filepath}:{line}`"]
        parts.append(f"- 问题: {issue}")
        parts.append(f"- 原因: {why}")
        if fix:
            parts.append(f"- 修复: {fix}")
        return "\n".join(parts)


# ============================================================
# 第七部分: CLI — HermesAgent审查调度
# ============================================================

def dispatch_review(
    files: List[str],
    description: str,
    plan: str = "",
    lines_changed: int = 0,
    is_new_file: bool = False,
    task_completed: bool = False,
    beny_requested: bool = False,
) -> Dict:
    """
    调度审查 — 天团审查引擎统一入口

    Returns:
        {
            "should_review": bool,
            "trigger_reason": str,
            "review_level": str,
            "template": str (Cold-Context审查模板),
            "red_lines_applied": [...],
        }
    """
    # 1. 判断是否触发
    should, reason, level = ReviewTrigger.should_review(
        lines_changed, is_new_file,
        LanguageDetector.detect(files[0] if files else ""),
        task_completed, beny_requested,
    )

    if not should:
        return {
            "should_review": False,
            "trigger_reason": reason,
            "review_level": "SKIP",
            "message": f"跳过审查: {reason}",
        }

    # 2. 生成审查模板
    report = ReviewReport(files, description, plan)
    template = report.generate_template()

    # 3. 适用红线规则
    red_lines = list(RED_LINES.keys())

    return {
        "should_review": True,
        "trigger_reason": reason,
        "review_level": level,
        "red_lines_active": red_lines,
        "template": template,
        "instructions": (
            f"[HermesAgent审查指令 v2.0]\n"
            f"触发: {reason} | 级别: {level}\n"
            f"红线规则: {' | '.join(RED_LINES[r]['rule'][:30] + '...' for r in red_lines[:3])}\n"
            f"语言: {LanguageDetector.detect(files[0]) if files else 'unknown'}\n"
            f"\n请基于以下 Cold-Context 模板进行审查，"
            f"不要引用会话历史。只评估代码产出。\n"
        ),
    }


def main():
    if len(sys.argv) < 2:
        print("天团审查引擎 v2.0")
        print()
        print("用法:")
        print("  python tiantuan_review_engine.py check <file> <lines>  — 判断是否触发审查")
        print("  python tiantuan_review_engine.py template <file1,file2> <desc>  — 生成审查模板")
        print("  python tiantuan_review_engine.py rules  — 显示红线规则")
        print("  python tiantuan_review_engine.py checklist <lang>  — 显示语言检查清单")
        return

    cmd = sys.argv[1].lower()

    if cmd == "check":
        filepath = sys.argv[2] if len(sys.argv) > 2 else "test.py"
        lines = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        result = dispatch_review(
            [filepath], "测试", lines_changed=lines,
            task_completed=True,
        )
        print(f"触发: {result['should_review']} | {result['trigger_reason']} | {result['review_level']}")

    elif cmd == "template":
        files = sys.argv[2].split(",") if len(sys.argv) > 2 else ["test.py"]
        desc = sys.argv[3] if len(sys.argv) > 3 else "测试功能"
        report = ReviewReport(files, desc)
        print(report.generate_template())

    elif cmd == "rules":
        for key, rule in RED_LINES.items():
            print(f"\n[{key}]")
            print(f"  规则: {rule['rule']}")
            print(f"  违反: {rule['violation']}")

    elif cmd == "checklist":
        lang = sys.argv[2] if len(sys.argv) > 2 else "python"
        print(LANGUAGE_GUIDES.get(lang, GENERAL_CHECKLIST))

    else:
        print(f"未知命令: {cmd}")


if __name__ == "__main__":
    main()
