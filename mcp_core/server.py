"""
Hermes MCP Server - 中枢指挥官服务

基于 Model Context Protocol (MCP) 的服务端实现
负责任务调度、工具管理、记忆读取

版本: 1.0.0
日期: 2026-04-29
"""

import asyncio
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from pathlib import Path

# MCP 协议
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool, 
    TextContent,
    GetPromptRequest,
    ListToolsRequest,
    CallToolRequest
)

from .dispatcher import Dispatcher
from .tool_registry import ToolRegistry
from .conflict_manager import ConflictManager
from .skill_chain import SkillChainExecutor
from .autonomous_learning import AutonomousLearning

logger = logging.getLogger(__name__)


class HermesMCPServer:
    """
    Hermes MCP 中枢指挥官服务端
    
    核心功能:
    1. 接收任务请求
    2. 调用调度引擎决策
    3. 执行工具
    4. 返回结果
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """初始化 MCP 服务端"""
        
        # 创建 MCP Server 实例
        self.server = Server("hermes-mcp-core")
        
        # 核心组件
        self.tool_registry = ToolRegistry()
        self.dispatcher = Dispatcher(self.tool_registry)
        self.conflict_manager = ConflictManager()
        self.skill_chain = SkillChainExecutor()
        self.autonomous_learning = AutonomousLearning()
        
        # 调度日志
        self.scheduling_logs: List[Dict[str, Any]] = []
        
        # 加载配置
        self.config = self._load_config(config_path)
        
        # 注册 MCP 处理器
        self._register_handlers()
        
        logger.info("Hermes MCP Server initialized")
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """加载配置"""
        default_config = {
            "name": "hermes-mcp-core",
            "version": "1.0.0",
            "port": 8765,
            "调度规则": {
                "场景优先级权重": 0.4,
                "成本最优权重": 0.3,
                "效率最高权重": 0.3
            },
            "冲突规则": {
                "Crawl4AI": ["Scrapling"],
                "Scrapling": ["Crawl4AI"],
                "Camoufox": ["Crawl4AI", "Scrapling"]
            },
            "自主学习": {
                "启用": True,
                "分析周期_小时": 24,
                "自动适配新工具": True
            }
        }
        
        if config_path and Path(config_path).exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def _register_handlers(self):
        """注册 MCP 协议处理器"""
        
        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """列出所有可用工具"""
            tools = []
            for tool_id, tool_info in self.tool_registry.get_all_tools().items():
                tools.append(Tool(
                    name=tool_id,
                    description=tool_info.get("description", ""),
                    inputSchema=tool_info.get("input_schema", {"type": "object"})
                ))
            return tools
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """调用工具"""
            try:
                # 1. 场景识别
                scene = self._identify_scene(name, arguments)
                
                # 2. 调度决策
                decision = await self.dispatcher.decide(
                    task_name=name,
                    arguments=arguments,
                    scene=scene
                )
                
                # 3. 冲突检测
                if not self.conflict_manager.check_safe(decision["selected_tool"]):
                    # 降级或等待
                    decision["selected_tool"] = self.conflict_manager.fallback(
                        decision["selected_tool"]
                    )
                
                # 4. 执行工具
                result = await self._execute_tool(
                    decision["selected_tool"],
                    arguments
                )
                
                # 5. 记录调度日志
                self._log_scheduling(
                    task=name,
                    decision=decision,
                    result=result,
                    scene=scene
                )
                
                # 6. 触发自主学习（异步）
                if self.config["自主学习"]["启用"]:
                    asyncio.create_task(
                        self.autonomous_learning.record_and_analyze(
                            self.scheduling_logs[-1]
                        )
                    )
                
                return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False))]
                
            except Exception as e:
                logger.error(f"Tool execution error: {e}")
                return [TextContent(type="text", text=f"错误: {str(e)}")]
    
    def _identify_scene(self, task_name: str, arguments: Dict) -> str:
        """识别任务场景"""
        # 场景优先级定义
        scene_keywords = {
            "紧急查询": ["search", "query", "find", "lookup"],
            "图像生成": ["generate", "image", "create", "draw"],
            "文档处理": ["convert", "pdf", "docx", "markdown"],
            "网页抓取": ["scrape", "crawl", "fetch", "read"],
            "自我进化": ["learn", "optimize", "improve", "evolve"]
        }
        
        task_lower = task_name.lower() + " " + json.dumps(arguments).lower()
        
        for scene, keywords in scene_keywords.items():
            if any(kw in task_lower for kw in keywords):
                return scene
        
        return "常规任务"
    
    async def _execute_tool(self, tool_name: str, arguments: Dict) -> Dict[str, Any]:
        """执行工具"""
        start_time = datetime.now()
        
        try:
            tool_func = self.tool_registry.get_tool_function(tool_name)
            result = await tool_func(**arguments) if asyncio.iscoroutinefunction(tool_func) else tool_func(**arguments)
            
            return {
                "success": True,
                "tool": tool_name,
                "result": result,
                "duration_ms": (datetime.now() - start_time).total_seconds() * 1000
            }
        except Exception as e:
            return {
                "success": False,
                "tool": tool_name,
                "error": str(e),
                "duration_ms": (datetime.now() - start_time).total_seconds() * 1000
            }
    
    def _log_scheduling(
        self, 
        task: str, 
        decision: Dict, 
        result: Dict,
        scene: str
    ):
        """记录调度日志"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "task": task,
            "scene": scene,
            "decision": decision,
            "result": result,
            "success": result.get("success", False)
        }
        
        self.scheduling_logs.append(log_entry)
        
        # 保留最近 1000 条日志
        if len(self.scheduling_logs) > 1000:
            self.scheduling_logs = self.scheduling_logs[-1000:]
        
        # 同步给自我进化模块
        self.autonomous_learning.receive_scheduling_log(log_entry)
    
    async def run(self):
        """运行 MCP 服务"""
        logger.info("Starting Hermes MCP Server...")
        
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )


# 便捷启动函数
async def main():
    """主入口"""
    logging.basicConfig(level=logging.INFO)
    
    server = HermesMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())
