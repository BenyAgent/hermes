# -*- coding: utf-8 -*-
"""
天团重生脚本 v1.0 — 打包 & 验证
===============================
用法:
  python tiantuan_rebirth.py pack     → 生成重生包 (TIANTUAN_REBIRTH.zip)
  python tiantuan_rebirth.py verify   → 验证当前环境完整性
  python tiantuan_rebirth.py report   → 生成完整性报告

目标: 拷贝到任何电脑 → 10分钟内立地重生
"""

import sys
import os
import io
import json
import zipfile
import hashlib
from pathlib import Path
from datetime import datetime

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

HOME = Path(os.path.expanduser("~"))
HERMES_DIR = HOME / ".codebuddy" / "hermes"
HOOKS_DIR = HOME / ".codebuddy" / "hooks"
SKILLS_DIR = HOME / ".codebuddy" / "skills"

# 重生包定义
REBIRTH_FILES = {
    # 天团自建引擎 (4个)
    "hermes/tiantuan_memory_enhancer.py": HERMES_DIR / "tiantuan_memory_enhancer.py",
    "hermes/tiantuan_memory_ops.py": HERMES_DIR / "tiantuan_memory_ops.py",
    "hermes/tiantuan_quality_engine.py": HERMES_DIR / "tiantuan_quality_engine.py",
    "hermes/tiantuan_review_engine.py": HERMES_DIR / "tiantuan_review_engine.py",
    # 知识管道
    "hermes/tiantuan_knowledge_pipeline.py": HERMES_DIR / "tiantuan_knowledge_pipeline.py",
    # 重生脚本
    "hermes/tiantuan_rebirth.py": HERMES_DIR / "tiantuan_rebirth.py",
    # Hermes 基础设施
    "hermes/hermes_memory_hub.py": HERMES_DIR / "hermes_memory_hub.py",
    "hermes/hermes_memory_manager.py": HERMES_DIR / "hermes_memory_manager.py",
    "hermes/hermes_hindsight_client.py": HERMES_DIR / "hermes_hindsight_client.py",
    "hermes/hermes_reflect_cli.py": HERMES_DIR / "hermes_reflect_cli.py",
    "hermes/hindsight_obsidian_sync.py": HERMES_DIR / "hindsight_obsidian_sync.py",
    "hermes/hindsight_mcp_server.py": HERMES_DIR / "hindsight_mcp_server.py",
    "hermes/session_bootstrap.py": HERMES_DIR / "session_bootstrap.py",
    "hermes/agent_memory_proxy.py": HERMES_DIR / "agent_memory_proxy.py",
    "hermes/approval_gate.py": HERMES_DIR / "approval_gate.py",
    # 仪表盘
    "hermes/tiantuan_dashboard.html": HERMES_DIR / "tiantuan_dashboard.html",
    # 重生总纲 + 宪章
    "hermes/TIANTUAN_REBIRTH.md": HERMES_DIR / "TIANTUAN_REBIRTH.md",
    "hermes/TIANTUAN_CHARTER.md": HERMES_DIR / "TIANTUAN_CHARTER.md",
    "hermes/browser_config.md": HERMES_DIR / "browser_config.md",
    # 全真拟人浏览器引擎
    "hermes/tiantuan_browser.py": HERMES_DIR / "tiantuan_browser.py",
    # @Blu Agent 定义
    "hermes/TIANTUAN_Blu/SKILL.md": HERMES_DIR / "TIANTUAN_Blu" / "SKILL.md",
    # Hooks (4个)
    "hooks/tiantuan_session_start.py": HOOKS_DIR / "tiantuan_session_start.py",
    "hooks/tiantuan_pre_tool.py": HOOKS_DIR / "tiantuan_pre_tool.py",
    "hooks/tiantuan_post_tool.py": HOOKS_DIR / "tiantuan_post_tool.py",
    "hooks/tiantuan_stop.py": HOOKS_DIR / "tiantuan_stop.py",
    # 配置
    "settings.json": HOME / ".codebuddy" / "settings.json",
    "models.json": HOME / ".codebuddy" / "models.json",
    # Docker
    "docker/docker-compose.yml": HOME / ".codebuddy" / "open-notebook" / "docker-compose.yml",
    "docker/.env": HOME / ".codebuddy" / "open-notebook" / ".env",
}

# Skills (动态)
SKILL_NAMES = [
    "requesting-code-review", "obsidian-claude-code", "mcp-builder",
    "obsidian-agent", "frontend-design", "planning-with-files-zh",
    "ui-ux-pro-max", "impeccable", "taste-skill", "awesome-design-md",
    "cli-anything", "21st-magic", "vision-analysis", "cloakbrowser", "brainstorming",
]

# Agent 上下文
CTX = Path(os.path.expanduser("~/.codebuddy/contexts"))
AGENT_CONTEXTS = {
    "contexts/.hyd_context.md": CTX / ".hyd_context.md",
    "contexts/.glo_context.md": CTX / ".glo_context.md",
    "contexts/.ct_context.md": CTX / ".ct_context.md",
    "contexts/.wm_context.md": CTX / ".wm_context.md",
    "contexts/.code_context.md": CTX / ".code_context.md",
    "contexts/.hermes_context.md": CTX / ".hermes_context.md",
    "contexts/.obsidian_context.md": CTX / ".obsidian_context.md",
    "contexts/.blu_context.md": CTX / ".blu_context.md",
}

# 天团协议
PROTOCOL_FILE = Path("c:/Users/Beny/CodeBuddy/20260430112424/.tiantuan_protocol.md")


def verify():
    """验证当前环境完整性"""
    print("=" * 60)
    print(" 天团重生验证 v1.0")
    print("=" * 60)

    results = {"ok": 0, "missing": 0, "total": 0}

    # 1. Python 模块
    print("\n[引擎 & 管道]")
    for name, path in REBIRTH_FILES.items():
        results["total"] += 1
        if path.exists():
            results["ok"] += 1
            print(f"  ✅ {name}")
        else:
            results["missing"] += 1
            print(f"  ❌ {name} — 缺失")

    # 2. Skills
    print("\n[Skills]")
    for skill in SKILL_NAMES:
        results["total"] += 1
        skill_md = SKILLS_DIR / skill / "SKILL.md"
        if skill_md.exists():
            results["ok"] += 1
            print(f"  ✅ {skill}")
        else:
            results["missing"] += 1
            print(f"  ❌ {skill} — 缺失")

    # 3. Agent Contexts
    print("\n[Agent Contexts]")
    for name, path in AGENT_CONTEXTS.items():
        results["total"] += 1
        if path.exists():
            results["ok"] += 1
            print(f"  ✅ {name}")
        else:
            results["missing"] += 1
            print(f"  ❌ {name} — 缺失")

    # 4. Protocol
    results["total"] += 1
    if PROTOCOL_FILE.exists():
        results["ok"] += 1
        print(f"\n[Protocol]\n  ✅ .tiantuan_protocol.md")
    else:
        results["missing"] += 1
        print(f"\n[Protocol]\n  ❌ .tiantuan_protocol.md — 缺失")

    # 5. Environment
    print("\n[Environment]")
    env_checks = {
        "SILICONFLOW_API_KEY": os.environ.get("SILICONFLOW_API_KEY", ""),
        "PYTHON_VERSION": sys.version.split()[0],
        "GIT": _check_git(),
    }
    for k, v in env_checks.items():
        status = "✅" if v else "⚠️"
        display = v[:20] + "..." if k == "SILICONFLOW_API_KEY" and v else v or "未设置"
        print(f"  {status} {k}: {display}")

    # Summary
    score = round(results["ok"] / max(results["total"], 1) * 100)
    print(f"\n{'=' * 60}")
    print(f" 完整度: {results['ok']}/{results['total']} ({score}%)")
    print(f" 缺失: {results['missing']}")
    print(f"{'=' * 60}")

    return score


SURVIVAL_DIR = Path("E:/天团重生包")

def pack(output_path: str = None):
    """打包重生包为 ZIP — 双输出: Obsidian归档 + E:\天团重生包\独立生存"""
    date = datetime.now().strftime("%Y%m%d")
    
    # 1. Obsidian 地面基地归档
    obsidian_base = Path("E:/Obsidian/天团知识库/天团")
    obsidian_base.mkdir(parents=True, exist_ok=True)
    
    # 2. 独立生存目录
    SURVIVAL_DIR.mkdir(parents=True, exist_ok=True)
    
    paths = [
        str(obsidian_base / "天团满配重生包.zip"),
        str(SURVIVAL_DIR / f"天团满配重生包_{date}.zip"),
    ]
    
    for p in paths:
        _do_pack(p)
    
    # 3. 清理 E:\天团重生包\ 保留最近 5 个版本
    keep = 5
    files = sorted(SURVIVAL_DIR.glob("天团满配重生包_*.zip"), key=lambda f: f.stat().st_mtime, reverse=True)
    for old in files[keep:]:
        old.unlink()
        print(f"[清理] 旧版 {old.name}")

def _do_pack(output_path: str):
    print(f"[打包] {output_path}")

    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        count = 0

        # Python 文件 + 仪表盘 + 总纲
        for name, path in REBIRTH_FILES.items():
            if path.exists():
                zf.write(path, arcname=name)
                count += 1

        # Skills
        for skill in SKILL_NAMES:
            skill_md = SKILLS_DIR / skill / "SKILL.md"
            if skill_md.exists():
                zf.write(skill_md, arcname=f"skills/{skill}/SKILL.md")
                count += 1

        # Agent Contexts
        for name, path in AGENT_CONTEXTS.items():
            if path.exists():
                zf.write(path, arcname=name)
                count += 1

        # Protocol
        if PROTOCOL_FILE.exists():
            zf.write(PROTOCOL_FILE, arcname="protocol/.tiantuan_protocol.md")
            count += 1

    print(f"[打包] 完成: {count} 文件 → {output_path}")
    return output_path


def report():
    """生成完整性报告"""
    score = verify()

    report_path = str(Path.home() / "TIANTUAN_REBIRTH_REPORT.txt")
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"天团重生完整性报告\n")
        f.write(f"生成时间: {datetime.now()}\n")
        f.write(f"完整度: {score}%\n\n")

        f.write("=== 缺失文件 ===\n")
        for name, path in REBIRTH_FILES.items():
            if not path.exists():
                f.write(f"  ❌ {name}\n")
        for skill in SKILL_NAMES:
            if not (SKILLS_DIR / skill / "SKILL.md").exists():
                f.write(f"  ❌ skills/{skill}/SKILL.md\n")

    print(f"[报告] {report_path}")
    return report_path


def _check_git() -> str:
    try:
        import subprocess
        r = subprocess.run(["git", "--version"], capture_output=True, text=True)
        return r.stdout.strip()
    except Exception:
        return ""


def main():
    if len(sys.argv) < 2:
        print("天团重生脚本 v1.0")
        print()
        print("用法:")
        print("  python tiantuan_rebirth.py verify   — 验证环境完整性")
        print("  python tiantuan_rebirth.py pack     — 打包重生 ZIP")
        print("  python tiantuan_rebirth.py report   — 生成完整性报告")
        return

    cmd = sys.argv[1].lower()

    if cmd == "verify":
        verify()
    elif cmd == "pack":
        pack()
    elif cmd == "report":
        report()
    else:
        print(f"未知命令: {cmd}")


if __name__ == "__main__":
    main()
