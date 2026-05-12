#!/usr/bin/env python3
"""
HermesAgent Hindsight 安装与验证脚本
天团核心记忆系统

使用方式:
    python setup_and_verify.py install  # 安装并验证
    python setup_and_verify.py status   # 查看状态
    python setup_and_verify.py test      # 测试记忆功能
"""

import os
import sys
import subprocess
import json
from pathlib import Path

# 路径配置
SCRIPT_DIR = Path(__file__).parent
CONFIG_PATH = SCRIPT_DIR / "hindsight-config.yaml"
CLIENT_PATH = SCRIPT_DIR / "hermes_hindsight_client.py"


def run_command(cmd: str) -> tuple:
    """运行命令并返回结果"""
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)


def check_hindsight_installed() -> bool:
    """检查 Hindsight 是否已安装"""
    success, stdout, _ = run_command("pip show hindsight-all")
    return success and "Version:" in stdout


def install_hindsight() -> bool:
    """安装 Hindsight"""
    print("📦 正在安装 Hindsight...")
    success, stdout, stderr = run_command("pip install hindsight-all")
    
    if success:
        print("✅ Hindsight 安装成功")
        return True
    else:
        print(f"❌ Hindsight 安装失败: {stderr}")
        return False


def check_api_key() -> bool:
    """检查 API Key"""
    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("HINDSIGHT_API_LLM_API_KEY")
    
    if api_key:
        print(f"✅ API Key 已配置 (长度: {len(api_key)})")
        return True
    else:
        print("⚠️ API Key 未配置")
        print("   请访问 https://hindsight.vectorize.io/ 获取 API Key")
        print("   然后设置环境变量: set OPENAI_API_KEY=your-key")
        return False


def check_config() -> dict:
    """检查配置文件"""
    status = {
        "config_exists": False,
        "bank_id": None,
        "mission": None,
        "directives_count": 0
    }
    
    if not CONFIG_PATH.exists():
        print("❌ 配置文件不存在")
        return status
    
    status["config_exists"] = True
    print("✅ 配置文件存在")
    
    # 解析配置文件
    try:
        import yaml
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        status["bank_id"] = config.get("bank_id", "hermes-team-core")
        status["mission"] = config.get("mission", "")[:100] + "..."
        status["directives_count"] = len(config.get("directives", []))
        
        print(f"   Bank ID: {status['bank_id']}")
        print(f"   Directives: {status['directives_count']} 条")
        
    except ImportError:
        print("⚠️ PyYAML 未安装，无法解析配置")
    except Exception as e:
        print(f"⚠️ 配置解析失败: {e}")
    
    return status


def test_connection() -> bool:
    """测试 Hindsight 连接"""
    print("\n🔍 测试 Hindsight 连接...")
    
    try:
        from hermes_hindsight_client import create_hermes_client
        
        client = create_hermes_client(str(CONFIG_PATH))
        
        # 检查 API Key
        api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("HINDSIGHT_API_LLM_API_KEY")
        if not api_key:
            print("❌ 无法测试：API Key 未配置")
            return False
        
        # 尝试初始化
        print("   正在初始化...")
        success = client.initialize(api_key)
        
        if success:
            print("✅ Hindsight 连接成功！")
            
            # 显示状态
            status = client.get_status()
            print(f"\n📊 Bank 状态:")
            print(f"   Bank ID: {status['bank_id']}")
            print(f"   Initialized: {status['initialized']}")
            
            # 关闭服务
            client.shutdown()
            return True
        else:
            print("❌ Hindsight 初始化失败")
            return False
            
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 连接测试失败: {e}")
        return False


def show_status():
    """显示状态"""
    print("=" * 50)
    print("HermesAgent Memory Status")
    print("=" * 50)
    print()
    
    # Hindsight 安装状态
    print("📦 Hindsight 安装状态:")
    if check_hindsight_installed():
        _, stdout, _ = run_command("pip show hindsight-all")
        for line in stdout.split('\n'):
            if 'Version:' in line or 'Summary:' in line:
                print(f"   {line.strip()}")
    print()
    
    # API Key 状态
    print("🔑 API Key 状态:")
    check_api_key()
    print()
    
    # 配置状态
    print("📄 配置状态:")
    check_config()
    print()


def do_install():
    """执行安装"""
    print("=" * 50)
    print("HermesAgent Hindsight 安装向导")
    print("=" * 50)
    print()
    
    # 1. 检查并安装 Hindsight
    if not check_hindsight_installed():
        if not install_hindsight():
            return False
    else:
        print("✅ Hindsight 已安装")
    
    print()
    
    # 2. 检查 API Key
    if not check_api_key():
        print()
        print("⚠️ 请先获取 API Key:")
        print("   1. 访问 https://hindsight.vectorize.io/")
        print("   2. 注册账号并获取 API Key")
        print("   3. 设置环境变量: set OPENAI_API_KEY=your-key")
        return False
    
    print()
    
    # 3. 检查配置
    print("📄 检查配置...")
    check_config()
    print()
    
    # 4. 测试连接
    if test_connection():
        print("\n" + "=" * 50)
        print("✅ 安装与验证完成！")
        print("=" * 50)
        print()
        print("📋 HermesAgent Hindsight Bank 配置:")
        print("   Mission: BenyAI天团任务分发核心·记忆之锚")
        print("   Directives: 100%合规，严禁中转...")
        print("   Disposition: 怀疑主义4级，简洁1级")
        print()
        print("🎯 下一步:")
        print("   1. 在 Python 中导入并初始化客户端")
        print("   2. 使用 client.retain() 存储记忆")
        print("   3. 使用 client.recall() 检索记忆")
        print("   4. 使用 client.reflect() 进行推理")
        return True
    
    return False


def do_test():
    """执行测试"""
    print("=" * 50)
    print("HermesAgent Hindsight 功能测试")
    print("=" * 50)
    print()
    
    if not check_api_key():
        return False
    
    try:
        from hermes_hindsight_client import create_hermes_client
        
        client = create_hermes_client(str(CONFIG_PATH))
        api_key = os.environ.get("OPENAI_API_KEY")
        
        if not client.initialize(api_key):
            return False
        
        # 测试 retain
        print("\n📝 测试 Retain (存储记忆)...")
        test_content = f"测试记忆 - {__import__('datetime').datetime.now().isoformat()}"
        if client.retain(test_content):
            print("✅ Retain 成功")
        else:
            print("❌ Retain 失败")
        
        # 测试 recall
        print("\n🔍 测试 Recall (检索记忆)...")
        results = client.recall("测试")
        print(f"✅ Recall 成功，返回 {len(results)} 条结果")
        
        # 测试 reflect
        print("\n🧠 测试 Reflect (推理)...")
        reflection = client.reflect("HermesAgent 的职责是什么")
        if reflection:
            print(f"✅ Reflect 成功: {reflection[:100]}...")
        
        # 关闭
        client.shutdown()
        print("\n✅ 所有测试完成")
        return True
        
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print(__doc__)
        show_status()
        return
    
    command = sys.argv[1].lower()
    
    if command == "install":
        success = do_install()
        sys.exit(0 if success else 1)
    elif command == "status":
        show_status()
    elif command == "test":
        success = do_test()
        sys.exit(0 if success else 1)
    else:
        print(f"未知命令: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
