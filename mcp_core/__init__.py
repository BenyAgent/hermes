"""
Hermes MCP Core - 中枢指挥官核心模块

角色定位: BenyAI 天团的中枢指挥官
核心职责: 
  - 接管所有工具调度权限
  - 读取记忆数据
  - 联动自我进化模块
  - 智能调度决策

版本: 1.0.0
日期: 2026-04-29
"""

__version__ = "1.0.0"
__author__ = "BenyAI Team"

from .server import HermesMCPServer
from .dispatcher import Dispatcher
from .tool_registry import ToolRegistry
from .conflict_manager import ConflictManager
from .skill_chain import SkillChainExecutor
from .autonomous_learning import AutonomousLearning

__all__ = [
    "HermesMCPServer",
    "Dispatcher", 
    "ToolRegistry",
    "ConflictManager",
    "SkillChainExecutor",
    "AutonomousLearning"
]
