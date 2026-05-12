"""
Conflict Manager - 冲突管理

检测并处理工具调用冲突，支持降级策略

版本: 1.0.0
日期: 2026-04-29
"""

import logging
from typing import Dict, List, Set, Optional, Any
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


class ConflictManager:
    """
    冲突管理器
    
    功能:
    1. 冲突规则定义
    2. 冲突检测
    3. 降级策略
    4. 并发控制
    """
    
    # 冲突矩阵 (工具A → 不能同时使用的工具列表)
    CONFLICT_MATRIX = {
        "crawl4ai": ["scrapling", "camoufox"],
        "scrapling": ["crawl4ai"],
        "camoufox": ["crawl4ai", "scrapling"],
        # 搜索工具可以同时使用
        "tavily_search": [],
        "duckduckgo_search": []
    }
    
    # 降级映射 (工具A → 降级后的替代工具)
    FALLBACK_MAP = {
        "crawl4ai": "jina_reader",
        "scrapling": "jina_reader",
        "camoufox": "scrapling",
        "scrapling": "jina_reader",
        "tavily_search": "duckduckgo_search",
        # 其他工具默认无降级
    }
    
    # 优先级规则 (同一时刻只能有一个高优先级工具运行)
    HIGH_PRIORITY_TOOLS = {"crawl4ai", "camoufox"}
    
    def __init__(self):
        """初始化冲突管理器"""
        
        # 当前正在运行的任务
        self.active_tasks: Dict[str, Dict[str, Any]] = {}
        
        # 任务等待队列
        self.waiting_queue: List[Dict[str, Any]] = []
        
        # 冲突统计
        self.conflict_stats: Dict[str, int] = defaultdict(int)
        
        logger.info("Conflict Manager initialized")
    
    def check_safe(self, tool_id: str) -> bool:
        """
        检查工具是否可以安全执行
        
        Args:
            tool_id: 工具ID
        
        Returns:
            bool: True 表示安全，False 表示有冲突
        """
        
        # 1. 检查高优先级冲突
        if tool_id in self.HIGH_PRIORITY_TOOLS:
            for active_id, active_info in self.active_tasks.items():
                if active_id in self.HIGH_PRIORITY_TOOLS:
                    logger.warning(f"High priority conflict: {tool_id} vs {active_id}")
                    self.conflict_stats[f"{tool_id}_blocked_by_{active_id}"] += 1
                    return False
        
        # 2. 检查冲突矩阵
        conflicts = self.CONFLICT_MATRIX.get(tool_id, [])
        for active_id in self.active_tasks.keys():
            if active_id in conflicts:
                logger.warning(f"Tool conflict: {tool_id} conflicts with {active_id}")
                self.conflict_stats[f"{tool_id}_conflicts_{active_id}"] += 1
                return False
        
        return True
    
    def register_task(self, task_id: str, tool_id: str, metadata: Dict[str, Any] = None):
        """
        注册任务到活动列表
        
        Args:
            task_id: 任务ID
            tool_id: 工具ID
            metadata: 任务元数据
        """
        
        self.active_tasks[task_id] = {
            "tool_id": tool_id,
            "started_at": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        logger.info(f"Task registered: {task_id} using {tool_id}")
    
    def unregister_task(self, task_id: str):
        """注销任务"""
        
        if task_id in self.active_tasks:
            del self.active_tasks[task_id]
            logger.info(f"Task unregistered: {task_id}")
            
            # 处理等待队列
            self._process_waiting_queue()
    
    def fallback(self, tool_id: str) -> str:
        """
        获取降级后的替代工具
        
        Args:
            tool_id: 原始工具ID
        
        Returns:
            str: 降级后的工具ID
        """
        
        fallback_tool = self.FALLBACK_MAP.get(tool_id, tool_id)
        
        # 检查降级工具是否也安全
        if fallback_tool != tool_id and not self.check_safe(fallback_tool):
            # 递归降级
            return self.fallback(fallback_tool)
        
        logger.info(f"Tool fallback: {tool_id} -> {fallback_tool}")
        
        return fallback_tool
    
    def queue_task(self, task_id: str, tool_id: str, priority: int = 5, metadata: Dict[str, Any] = None):
        """
        将任务加入等待队列
        
        Args:
            task_id: 任务ID
            tool_id: 工具ID
            priority: 优先级 (1-10)
            metadata: 元数据
        """
        
        entry = {
            "task_id": task_id,
            "tool_id": tool_id,
            "priority": priority,
            "queued_at": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        # 按优先级插入
        inserted = False
        for i, item in enumerate(self.waiting_queue):
            if priority > item["priority"]:
                self.waiting_queue.insert(i, entry)
                inserted = True
                break
        
        if not inserted:
            self.waiting_queue.append(entry)
        
        logger.info(f"Task queued: {task_id} (priority: {priority})")
    
    def _process_waiting_queue(self):
        """处理等待队列"""
        
        for entry in self.waiting_queue[:]:  # 复制列表避免迭代修改
            if self.check_safe(entry["tool_id"]):
                self.waiting_queue.remove(entry)
                # 可以触发回调或通知
                logger.info(f"Task can proceed: {entry['task_id']}")
    
    def get_active_tools(self) -> List[str]:
        """获取当前活动的工具列表"""
        return list(self.active_tasks.keys())
    
    def get_conflict_stats(self) -> Dict[str, int]:
        """获取冲突统计"""
        return dict(self.conflict_stats)
    
    def add_conflict_rule(self, tool_a: str, tool_b: str, bidirectional: bool = True):
        """
        添加冲突规则
        
        Args:
            tool_a: 工具A
            tool_b: 工具B
            bidirectional: 是否双向冲突
        """
        
        if tool_a not in self.CONFLICT_MATRIX:
            self.CONFLICT_MATRIX[tool_a] = []
        
        self.CONFLICT_MATRIX[tool_a].append(tool_b)
        
        if bidirectional:
            if tool_b not in self.CONFLICT_MATRIX:
                self.CONFLICT_MATRIX[tool_b] = []
            self.CONFLICT_MATRIX[tool_b].append(tool_a)
        
        logger.info(f"Conflict rule added: {tool_a} <-> {tool_b}")
    
    def add_fallback_rule(self, tool: str, fallback: str):
        """添加降级规则"""
        self.FALLBACK_MAP[tool] = fallback
        logger.info(f"Fallback rule added: {tool} -> {fallback}")
    
    def is_high_priority(self, tool_id: str) -> bool:
        """检查是否为高优先级工具"""
        return tool_id in self.HIGH_PRIORITY_TOOLS
    
    def export_rules(self) -> Dict[str, Any]:
        """导出冲突规则"""
        return {
            "conflict_matrix": self.CONFLICT_MATRIX,
            "fallback_map": self.FALLBACK_MAP,
            "high_priority_tools": list(self.HIGH_PRIORITY_TOOLS),
            "exported_at": datetime.now().isoformat()
        }


# 上下文管理器支持
class TaskContext:
    """任务上下文 - 用于自动注册/注销任务"""
    
    def __init__(self, conflict_manager: ConflictManager, task_id: str, tool_id: str, metadata: Dict = None):
        self.cm = conflict_manager
        self.task_id = task_id
        self.tool_id = tool_id
        self.metadata = metadata
    
    def __enter__(self):
        if self.cm.check_safe(self.tool_id):
            self.cm.register_task(self.task_id, self.tool_id, self.metadata)
            return True
        return False
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.cm.unregister_task(self.task_id)
