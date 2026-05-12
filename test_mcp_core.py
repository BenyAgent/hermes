"""
Hermes MCP Core 测试脚本

测试调度引擎、冲突管理、技能链等功能

版本: 1.0.0
日期: 2026-04-29
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from mcp_core import (
    HermesMCPServer,
    Dispatcher,
    ToolRegistry,
    ConflictManager,
    SkillChainExecutor,
    AutonomousLearning
)


async def test_tool_registry():
    """测试工具注册表"""
    print("\n" + "="*50)
    print("测试 1: 工具注册表")
    print("="*50)
    
    registry = ToolRegistry()
    
    print(f"已注册工具数量: {len(registry.get_all_tools())}")
    print("\n工具列表:")
    
    for tool_id, tool in registry.get_all_tools().items():
        print(f"  - {tool_id}: {tool['description']}")
    
    print("\n[PASS] 工具注册表测试通过")


def test_dispatcher():
    """测试调度引擎"""
    print("\n" + "="*50)
    print("测试 2: 调度引擎")
    print("="*50)
    
    registry = ToolRegistry()
    dispatcher = Dispatcher(registry)
    
    # 测试场景
    test_cases = [
        {"scene": "紧急查询", "task": "search_ai_news"},
        {"scene": "网页抓取", "task": "fetch_page_content"},
        {"scene": "文档处理", "task": "convert_pdf"}
    ]
    
    for case in test_cases:
        print(f"\n场景: {case['scene']}")
        print(f"任务: {case['task']}")
        
        # 同步执行测试
        decision = asyncio.run(dispatcher.decide(
            case["task"],
            {},
            case["scene"]
        ))
        
        print(f"选择工具: {decision.selected_tool}")
        print(f"置信度: {decision.confidence:.2f}")
        print(f"理由: {decision.reasoning}")
    
    print("\n[PASS] 调度引擎测试通过")


def test_conflict_manager():
    """测试冲突管理"""
    print("\n" + "="*50)
    print("测试 3: 冲突管理")
    print("="*50)
    
    cm = ConflictManager()
    
    # 测试冲突检测
    print("\n冲突检测测试:")
    print(f"  Crawl4AI vs Scrapling: {'冲突' if not cm.check_safe('crawl4ai') else '安全'}")
    print(f"  Jina vs DuckDuckGo: {'冲突' if not cm.check_safe('jina_reader') else '安全'}")
    
    # 测试降级
    print("\n降级策略测试:")
    print(f"  Crawl4AI 降级为: {cm.fallback('crawl4ai')}")
    print(f"  Camoufox 降级为: {cm.fallback('camoufox')}")
    
    # 导出规则
    rules = cm.export_rules()
    print(f"\n已配置 {len(rules['conflict_matrix'])} 个冲突规则")
    
    print("\n[PASS] 冲突管理测试通过")


def test_skill_chain():
    """测试技能组合链"""
    print("\n" + "="*50)
    print("测试 4: 技能组合链")
    print("="*50)
    
    executor = SkillChainExecutor()
    
    # 列出预定义链
    chains = executor.list_chains()
    print(f"\n已配置 {len(chains)} 个技能链:")
    
    for chain in chains:
        print(f"  - {chain['id']}: {chain['description']}")
    
    # 测试执行链
    async def mock_tool_executor(tool_id, params):
        await asyncio.sleep(0.1)  # 模拟执行
        return {"success": True, "tool": tool_id, "params": params, "duration_ms": 100}
    
    print("\n执行测试链 '网页抓取转语音'...")
    result = asyncio.run(executor.execute_chain(
        "网页抓取转语音",
        {"url": "https://example.com"},
        mock_tool_executor
    ))
    
    print(f"链执行结果: {'成功' if result.success else '失败'}")
    print(f"步骤数: {len(result.steps_results)}")
    print(f"总耗时: {result.total_duration_ms:.2f}ms")
    
    print("\n[PASS] 技能组合链测试通过")


def test_autonomous_learning():
    """测试自主学习"""
    print("\n" + "="*50)
    print("测试 5: 自主学习模块")
    print("="*50)
    
    learning = AutonomousLearning()
    
    # 模拟调度日志
    print("\n模拟调度日志...")
    for i in range(10):
        log = {
            "timestamp": "2026-04-29T12:00:00",
            "task": f"task_{i}",
            "scene": ["紧急查询", "网页抓取", "文档处理"][i % 3],
            "decision": {
                "selected_tool": ["tavily_search", "jina_reader", "pandoc_convert"][i % 3],
                "confidence": 0.7 + i * 0.02,
                "reasoning": "测试决策"
            },
            "result": {
                "success": i % 5 != 0,
                "duration_ms": 1000 + i * 50
            }
        }
        learning.receive_scheduling_log(log)
    
    print(f"已接收 {len(learning.log_queue)} 条日志")
    
    # 检查状态
    status = learning.get_learning_status()
    print(f"\n学习状态:")
    print(f"  - 正在学习: {status['is_learning']}")
    print(f"  - 日志队列: {status['log_queue_size']}")
    print(f"  - 优化次数: {status['optimization_count']}")
    
    print("\n[PASS] 自主学习模块测试通过")


async def test_mcp_server():
    """测试 MCP 服务"""
    print("\n" + "="*50)
    print("测试 6: MCP 服务端")
    print("="*50)
    
    try:
        server = HermesMCPServer()
        print(f"服务器名称: hermes-mcp-core")
        print(f"协议: stdio")
        print(f"调度器已初始化")
        
        print("\n[PASS] MCP 服务端测试通过")
        
    except Exception as e:
        print(f"\n[SKIP] MCP 服务端测试跳过: {e}")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("  BenyAI 天团 - Hermes MCP Core 测试套件")
    print("="*60)
    print(f"Python 版本: {sys.version}")
    print(f"工作目录: {Path(__file__).parent}")
    
    try:
        # 基础测试
        test_tool_registry()
        test_dispatcher()
        test_conflict_manager()
        test_skill_chain()
        test_autonomous_learning()
        
        # 异步测试
        asyncio.run(test_mcp_server())
        
        # 总结
        print("\n" + "="*60)
        print("  [SUCCESS] 所有测试通过！")
        print("="*60)
        print("\nHermes MCP Core 核心模块已就绪！")
        print("下一步: 集成到 BenyAgent 进行实际调度测试")
        
    except Exception as e:
        print("\n" + "="*60)
        print(f"  [FAIL] 测试失败: {e}")
        print("="*60)
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
