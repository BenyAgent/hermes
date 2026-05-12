"""
Tool Registry - 工具注册表

负责管理所有可用工具的元数据、权限、成本和性能数据

版本: 1.0.0
日期: 2026-04-29
"""

import json
import logging
from typing import Dict, List, Any, Callable, Optional
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


class ToolRegistry:
    """
    工具注册表
    
    功能:
    1. 工具元数据管理
    2. 工具分类
    3. 成本追踪
    4. 性能统计
    """
    
    # 工具优先级定义
    TOOL_PRIORITIES = {
        # 抓取工具
        "jina_reader": {"priority": 8, "cost": 1, "avg_time_ms": 500, "category": "抓取"},
        "crawl4ai": {"priority": 6, "cost": 5, "avg_time_ms": 5000, "category": "抓取"},
        "scrapling": {"priority": 7, "cost": 2, "avg_time_ms": 800, "category": "抓取"},
        "camoufox": {"priority": 5, "cost": 8, "avg_time_ms": 3000, "category": "抓取"},
        
        # 搜索工具
        "tavily_search": {"priority": 9, "cost": 3, "avg_time_ms": 1000, "category": "搜索"},
        "duckduckgo_search": {"priority": 7, "cost": 1, "avg_time_ms": 1500, "category": "搜索"},
        
        # 文档工具
        "pandoc_convert": {"priority": 7, "cost": 2, "avg_time_ms": 2000, "category": "文档"},
        "marker_pdf": {"priority": 6, "cost": 4, "avg_time_ms": 3000, "category": "文档"},
        
        # 表达工具
        "whisper_speech": {"priority": 7, "cost": 5, "avg_time_ms": 3000, "category": "表达"},
        "tts_speak": {"priority": 6, "cost": 3, "avg_time_ms": 2000, "category": "表达"},
        
        # 自我进化
        "self_optimize": {"priority": 3, "cost": 10, "avg_time_ms": 10000, "category": "进化"}
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """初始化工具注册表"""
        
        self.tools: Dict[str, Dict[str, Any]] = {}
        self.tool_functions: Dict[str, Callable] = {}
        self.tool_stats: Dict[str, Dict[str, Any]] = {}
        
        # 加载配置
        self._load_tools_from_config()
        
        # 注册默认工具
        self._register_default_tools()
        
        logger.info(f"Tool Registry initialized with {len(self.tools)} tools")
    
    def _load_tools_from_config(self):
        """从配置文件加载工具"""
        default_config_path = Path(__file__).parent.parent / "config" / "tool_priorities.yaml"
        
        if default_config_path.exists():
            # YAML 解析逻辑（简化版）
            logger.info(f"Loading tool config from {default_config_path}")
    
    def _register_default_tools(self):
        """注册默认工具"""
        
        # 抓取工具
        self.register_tool(
            tool_id="jina_reader",
            description="单页精准抓取，AI优化格式输出",
            category="抓取",
            priority=8,
            cost=1,
            avg_time_ms=500,
            input_schema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "目标URL"}
                },
                "required": ["url"]
            }
        )
        
        self.register_tool(
            tool_id="crawl4ai",
            description="大规模批量抓取，深度爬取",
            category="抓取",
            priority=6,
            cost=5,
            avg_time_ms=5000,
            input_schema={
                "type": "object",
                "properties": {
                    "urls": {"type": "array", "items": {"type": "string"}},
                    "depth": {"type": "integer", "default": 2}
                },
                "required": ["urls"]
            }
        )
        
        self.register_tool(
            tool_id="scrapling",
            description="智能解析反爬页面",
            category="抓取",
            priority=7,
            cost=2,
            avg_time_ms=800,
            input_schema={
                "type": "object",
                "properties": {
                    "url": {"type": "string"},
                    "selectors": {"type": "object"}
                },
                "required": ["url"]
            }
        )
        
        self.register_tool(
            tool_id="camoufox",
            description="反检测浏览器，绕过Bot检测",
            category="抓取",
            priority=5,
            cost=8,
            avg_time_ms=3000,
            input_schema={
                "type": "object",
                "properties": {
                    "url": {"type": "string"},
                    "actions": {"type": "array", "items": {"type": "string"}}
                },
                "required": ["url"]
            }
        )
        
        # 搜索工具
        self.register_tool(
            tool_id="tavily_search",
            description="AI优化精准搜索",
            category="搜索",
            priority=9,
            cost=3,
            avg_time_ms=1000,
            input_schema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "max_results": {"type": "integer", "default": 5}
                },
                "required": ["query"]
            }
        )
        
        self.register_tool(
            tool_id="duckduckgo_search",
            description="兜底免费搜索，无API限制",
            category="搜索",
            priority=7,
            cost=1,
            avg_time_ms=1500,
            input_schema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "max_results": {"type": "integer", "default": 10}
                },
                "required": ["query"]
            }
        )
        
        # 文档工具
        self.register_tool(
            tool_id="pandoc_convert",
            description="通用格式转换，支持30+格式",
            category="文档",
            priority=7,
            cost=2,
            avg_time_ms=2000,
            input_schema={
                "type": "object",
                "properties": {
                    "input_file": {"type": "string"},
                    "output_format": {"type": "string"},
                    "output_file": {"type": "string"}
                },
                "required": ["input_file", "output_format"]
            }
        )
        
        self.register_tool(
            tool_id="marker_pdf",
            description="PDF转Markdown，高精度解析",
            category="文档",
            priority=6,
            cost=4,
            avg_time_ms=3000,
            input_schema={
                "type": "object",
                "properties": {
                    "pdf_path": {"type": "string"},
                    "output_path": {"type": "string"}
                },
                "required": ["pdf_path"]
            }
        )
    
    def register_tool(
        self,
        tool_id: str,
        description: str,
        category: str,
        priority: int = 5,
        cost: int = 5,
        avg_time_ms: int = 2000,
        input_schema: Dict[str, Any] = None,
        function: Callable = None
    ):
        """注册工具"""
        
        self.tools[tool_id] = {
            "id": tool_id,
            "description": description,
            "category": category,
            "priority": priority,
            "cost": cost,
            "avg_time_ms": avg_time_ms,
            "input_schema": input_schema or {"type": "object"},
            "registered_at": datetime.now().isoformat()
        }
        
        if function:
            self.tool_functions[tool_id] = function
        
        # 初始化统计数据
        self.tool_stats[tool_id] = {
            "total_calls": 0,
            "success_calls": 0,
            "failed_calls": 0,
            "total_time_ms": 0,
            "last_used": None
        }
        
        logger.info(f"Registered tool: {tool_id}")
    
    def register_tool_function(self, tool_id: str, func: Callable):
        """注册工具执行函数"""
        if tool_id in self.tools:
            self.tool_functions[tool_id] = func
        else:
            logger.warning(f"Tool {tool_id} not registered yet")
    
    def get_tool(self, tool_id: str) -> Optional[Dict[str, Any]]:
        """获取工具信息"""
        return self.tools.get(tool_id)
    
    def get_all_tools(self) -> Dict[str, Dict[str, Any]]:
        """获取所有工具"""
        return self.tools.copy()
    
    def get_tools_by_category(self, category: str) -> List[Dict[str, Any]]:
        """按类别获取工具"""
        return [
            tool for tool in self.tools.values()
            if tool.get("category") == category
        ]
    
    def get_tool_function(self, tool_id: str) -> Optional[Callable]:
        """获取工具执行函数"""
        return self.tool_functions.get(tool_id)
    
    def update_stats(self, tool_id: str, success: bool, duration_ms: float):
        """更新工具统计"""
        if tool_id in self.tool_stats:
            stats = self.tool_stats[tool_id]
            stats["total_calls"] += 1
            stats["total_time_ms"] += duration_ms
            
            if success:
                stats["success_calls"] += 1
            else:
                stats["failed_calls"] += 1
            
            stats["last_used"] = datetime.now().isoformat()
    
    def get_tool_stats(self, tool_id: str) -> Optional[Dict[str, Any]]:
        """获取工具统计"""
        stats = self.tool_stats.get(tool_id, {})
        
        if stats.get("total_calls", 0) > 0:
            stats["success_rate"] = stats["success_calls"] / stats["total_calls"]
            stats["avg_time_ms"] = stats["total_time_ms"] / stats["total_calls"]
        else:
            stats["success_rate"] = 0
            stats["avg_time_ms"] = self.tools.get(tool_id, {}).get("avg_time_ms", 2000)
        
        return stats
    
    def auto_discover_tools(self):
        """自动发现新工具"""
        skills_dir = Path("c:/Users/Beny/.codebuddy/skills")
        
        for skill_dir in skills_dir.iterdir():
            if not skill_dir.is_dir():
                continue
            
            # 检查是否有 tools.py
            tools_py = skill_dir / "tools.py"
            if tools_py.exists() and skill_dir.name not in self.tools:
                logger.info(f"Auto-discovered new tool: {skill_dir.name}")
                # 自动注册
                self.register_tool(
                    tool_id=skill_dir.name,
                    description=f"自动发现: {skill_dir.name}",
                    category="待分类",
                    priority=5,
                    cost=5,
                    avg_time_ms=2000
                )
    
    def export_registry(self) -> Dict[str, Any]:
        """导出注册表"""
        return {
            "tools": self.tools,
            "stats": self.tool_stats,
            "exported_at": datetime.now().isoformat()
        }
    
    def get_scheduling_data(self) -> Dict[str, Dict[str, Any]]:
        """获取调度数据（供调度器使用）"""
        data = {}
        
        for tool_id, tool in self.tools.items():
            stats = self.get_tool_stats(tool_id)
            data[tool_id] = {
                **tool,
                "stats": stats,
                "efficiency_score": self._calculate_efficiency(tool_id)
            }
        
        return data
    
    def _calculate_efficiency(self, tool_id: str) -> float:
        """计算工具效率分数"""
        tool = self.tools.get(tool_id, {})
        stats = self.get_tool_stats(tool_id)
        
        # 效率 = 成功率 / 平均响应时间
        success_rate = stats.get("success_rate", 1.0)
        avg_time = stats.get("avg_time_ms", tool.get("avg_time_ms", 2000))
        
        return (success_rate * 1000) / (avg_time + 1)


# 全局实例
_registry_instance: Optional[ToolRegistry] = None


def get_registry() -> ToolRegistry:
    """获取全局注册表实例"""
    global _registry_instance
    
    if _registry_instance is None:
        _registry_instance = ToolRegistry()
    
    return _registry_instance
