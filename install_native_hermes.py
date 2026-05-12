"""
原生 Hermes Agent 安装脚本
===========================
用于在 Windows 环境下安装和配置原生 Hermes Agent

参考: https://hermes-agent.nousresearch.com/docs/
"""

import os
import sys
import subprocess
import platform

def print_step(step_num, description):
    print(f"\n{'='*60}")
    print(f"步骤 {step_num}: {description}")
    print('='*60)

def check_system():
    """检查系统环境"""
    print_step(1, "检查系统环境")
    
    print(f"操作系统: {platform.system()} {platform.release()}")
    print(f"Python 版本: {sys.version}")
    print(f"工作目录: {os.getcwd()}")
    
    # 检查必要工具
    tools = ['git', 'docker']
    for tool in tools:
        result = subprocess.run(f"where {tool}" if platform.system() == "Windows" else f"which {tool}", 
                              shell=True, capture_output=True)
        if result.returncode == 0:
            print(f"✓ {tool} 已安装")
        else:
            print(f"✗ {tool} 未安装")

def install_hermes_cli():
    """安装 Hermes CLI"""
    print_step(2, "安装 Hermes CLI")
    
    system = platform.system()
    
    if system == "Windows":
        # Windows 安装方式
        print("检测到 Windows 系统")
        print("\n安装选项:")
        print("1. WSL2 (推荐) - 完整的 Linux 环境")
        print("2. Docker - 容器化部署")
        print("3. Git Bash - 轻量级方案")
        
        choice = input("\n请选择安装方式 (1/2/3): ").strip()
        
        if choice == "1":
            print("\n请在 WSL2 终端中运行:")
            print("  curl -L https://github.com/NousResearch/hermes-agent/releases/latest | sh")
        elif choice == "2":
            print("\n请确保 Docker 已安装，然后运行:")
            print("  docker pull nousresearch/hermes-agent")
        else:
            print("\n请在 Git Bash 中运行:")
            print("  curl -L https://github.com/NousResearch/hermes-agent/releases/latest | sh")
    else:
        # Unix 系统
        print("检测到 Unix/Linux/macOS 系统")
        print("\n运行以下命令安装:")
        print("  curl -L https://github.com/NousResearch/hermes-agent/releases/latest | sh")
        print("\n或使用 Homebrew (macOS):")
        print("  brew install nousresearch/hermes-agent")

def configure_hermes():
    """配置 Hermes"""
    print_step(3, "配置 Hermes")
    
    config_dir = os.path.join(os.getcwd(), "benyai-hermes")
    os.makedirs(config_dir, exist_ok=True)
    
    # 创建 hermes.yaml 配置文件
    config_content = """# BenyAI Hermes 配置
# 原生 Hermes Agent (Nous Research)
# 生成时间: 2026-04-29

name: BenyAI-Hermes
profile: benyai-team

# Mission (身份描述)
mission: |
  BenyAI天团任务分发核心·记忆之锚
  不执行业务动作，只做记忆管理与进化优化。
  
  核心职责：
  - 任务拆解与调度分派
  - 状态追踪与归档记录
  - 记忆权威与知识校准
  - 自我进化闭环维护

# Directives (硬规则)
directives:
  - "100%合规，严禁中转或代理模式"
  - "所有任务必经Hermes，禁止跳过记忆中枢"
  - "任务完成必须回写，未回写=任务未闭环"
  - "结论先行，零废话，像素级精准"

# Disposition (风格)
disposition:
  skepticism: 4
  literalism: 4
  empathy: 2

# Memory (记忆系统)
memory:
  type: hybrid
  providers:
    - type: hindsight
      config:
        api_key: hsk_cfb108e01f9e592795f73cddb257bbd5_b4368852ef6ec14f
        bank_id: BenyAI
    - type: local
      path: ./memory

# Skills (技能)
skills:
  auto_create: true
  persist_experience: true
  path: ./skills

# Learning Loop (学习闭环)
learning:
  periodic_nudge: true
  skill_self_improve: true
  fts5_search: true
  llm_summarization: true

# Model (模型)
model:
  provider: openai
  model: gpt-4o-mini

# Security (安全)
security:
  command_approval: true
  container_isolation: true
"""
    
    config_path = os.path.join(config_dir, "hermes.yaml")
    with open(config_path, 'w', encoding='utf-8') as f:
        f.write(config_content)
    
    print(f"✓ 配置文件已创建: {config_path}")

def migrate_memory():
    """迁移记忆"""
    print_step(4, "迁移记忆")
    
    # 记忆源目录
    source_dir = r"E:\Obsidian\04-HermesAgent-记忆中枢"
    target_dir = os.path.join(os.getcwd(), "benyai-hermes", "memory")
    
    print(f"源目录: {source_dir}")
    print(f"目标目录: {target_dir}")
    
    # 需要迁移的文件
    files_to_migrate = [
        ("Agent配置/使命说明书.md", "mission.md"),
        ("共享记忆/Beny核心底线指令.md", "beny-rules.md"),
        ("共享记忆/最新归档摘要.md", "archive-summary.md"),
    ]
    
    os.makedirs(target_dir, exist_ok=True)
    
    print("\n迁移文件:")
    for source_subpath, target_name in files_to_migrate:
        source_path = os.path.join(source_dir, source_subpath)
        target_path = os.path.join(target_dir, target_name)
        
        if os.path.exists(source_path):
            # 读取并转换
            with open(source_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            with open(target_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"  ✓ {source_subpath} -> {target_name}")
        else:
            print(f"  ✗ {source_subpath} 未找到")

def main():
    print("="*60)
    print("原生 Hermes Agent 安装向导")
    print("="*60)
    print("\n这将帮助您在本地部署原生 Hermes Agent (Nous Research)")
    print("并整合 BenyAI天团的记忆和经验。")
    
    check_system()
    install_hermes_cli()
    configure_hermes()
    migrate_memory()
    
    print("\n" + "="*60)
    print("安装配置完成!")
    print("="*60)
    print("\n下一步:")
    print("1. 安装 Hermes CLI (根据您的系统选择合适的方式)")
    print("2. 配置 API Key")
    print("3. 初始化 Hermes 项目")
    print("4. 运行 hermes start 启动原生 Hermes Agent")

if __name__ == "__main__":
    main()
