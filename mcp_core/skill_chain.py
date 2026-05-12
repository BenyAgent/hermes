"""
Skill Chain Executor - 技能组合链执行器

支持工具组合调用，如 "Jina Reader 抓取 → Marker 转 PDF → Whisper 语音解读"

版本: 1.0.0
日期: 2026-04-29
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ChainStep:
    """链步骤"""
    step_id: str
    tool_id: str
    input_mapping: Dict[str, str]  # {"result_field": "previous_step.output_field"}
    params: Dict[str, Any]  # 额外参数
    condition: Optional[str] = None  # 执行条件


@dataclass
class ChainResult:
    """链执行结果"""
    chain_id: str
    success: bool
    steps_results: List[Dict[str, Any]]
    total_duration_ms: float
    error: Optional[str] = None


class SkillChainExecutor:
    """
    技能组合链执行器
    
    功能:
    1. 定义工具组合链
    2. 自动串联工具输入输出
    3. 条件执行
    4. 错误处理与回滚
    """
    
    # 预定义组合链模板
    PREDEFINED_CHAINS = {
        "网页抓取转语音": {
            "steps": [
                {"tool": "jina_reader", "output": "markdown"},
                {"tool": "whisper_speech", "input_map": {"text": "markdown"}}
            ],
            "description": "抓取网页 → 转为语音播报"
        },
        "批量抓取转文档": {
            "steps": [
                {"tool": "crawl4ai", "output": "pages"},
                {"tool": "marker_pdf", "input_map": {"content": "pages"}}
            ],
            "description": "批量抓取 → 合并为PDF"
        },
        "搜索聚合分析": {
            "steps": [
                {"tool": "tavily_search", "output": "results"},
                {"tool": "tavily_search", "input_map": {"query": "results"}}
            ],
            "description": "多源搜索 → 聚合结果"
        },
        "PDF转可检索文档": {
            "steps": [
                {"tool": "marker_pdf", "output": "markdown"},
                {"tool": "pandoc_convert", "input_map": {"input_file": "markdown"}}
            ],
            "description": "PDF解析 → 格式转换"
        },
        "深度研究链": {
            "steps": [
                {"tool": "tavily_search", "output": "initial_results"},
                {"tool": "jina_reader", "input_map": {"url": "top_result"}, "output": "detail"},
                {"tool": "scrapling", "input_map": {"url": "detail.url"}}
            ],
            "description": "搜索 → 读取详情 → 深度解析"
        }
    }
    
    def __init__(self, tool_registry=None):
        """初始化执行器"""
        
        self.tool_registry = tool_registry
        self.execution_history: List[ChainResult] = []
        self.custom_chains: Dict[str, List[ChainStep]] = {}
        
        # 加载预定义链
        for chain_id, chain_def in self.PREDEFINED_CHAINS.items():
            self._register_predefined_chain(chain_id, chain_def)
        
        logger.info(f"Skill Chain Executor initialized with {len(self.PREDEFINED_CHAINS)} predefined chains")
    
    def _register_predefined_chain(self, chain_id: str, chain_def: Dict[str, Any]):
        """注册预定义链"""
        
        steps = []
        for i, step_def in enumerate(chain_def["steps"]):
            step = ChainStep(
                step_id=f"{chain_id}_step_{i}",
                tool_id=step_def["tool"],
                input_mapping=step_def.get("input_map", {}),
                params=step_def.get("params", {}),
                condition=step_def.get("condition")
            )
            steps.append(step)
        
        self.custom_chains[chain_id] = steps
    
    def register_chain(self, chain_id: str, steps: List[ChainStep]):
        """注册自定义链"""
        self.custom_chains[chain_id] = steps
        logger.info(f"Custom chain registered: {chain_id}")
    
    async def execute_chain(
        self,
        chain_id: str,
        initial_input: Dict[str, Any],
        tool_executor: Callable
    ) -> ChainResult:
        """
        执行技能链
        
        Args:
            chain_id: 链ID
            initial_input: 初始输入
            tool_executor: 工具执行函数 (tool_id, params) -> result
        
        Returns:
            ChainResult: 执行结果
        """
        
        if chain_id not in self.custom_chains:
            logger.error(f"Chain not found: {chain_id}")
            return ChainResult(
                chain_id=chain_id,
                success=False,
                steps_results=[],
                total_duration_ms=0,
                error=f"Chain not found: {chain_id}"
            )
        
        steps = self.custom_chains[chain_id]
        steps_results = []
        context = initial_input.copy()  # 上下文传递
        start_time = datetime.now()
        
        logger.info(f"Executing chain: {chain_id} ({len(steps)} steps)")
        
        for i, step in enumerate(steps):
            try:
                # 1. 解析输入映射
                params = self._resolve_input_mapping(step, context, steps_results)
                
                # 2. 检查条件
                if step.condition and not self._evaluate_condition(step.condition, context):
                    logger.info(f"Step {i} skipped due to condition")
                    steps_results.append({
                        "step_id": step.step_id,
                        "skipped": True,
                        "reason": f"Condition not met: {step.condition}"
                    })
                    continue
                
                # 3. 执行工具
                logger.info(f"Executing step {i}: {step.tool_id}")
                
                result = await tool_executor(step.tool_id, params)
                
                # 4. 保存结果到上下文
                context[f"{step.tool_id}_result"] = result
                
                # 如果有输出字段，保存
                if "output" in step.params:
                    context[step.params["output"]] = result
                
                steps_results.append({
                    "step_id": step.step_id,
                    "tool_id": step.tool_id,
                    "params": params,
                    "result": result,
                    "success": True,
                    "duration_ms": result.get("duration_ms", 0) if isinstance(result, dict) else 0
                })
                
            except Exception as e:
                logger.error(f"Chain execution error at step {i}: {e}")
                
                steps_results.append({
                    "step_id": step.step_id,
                    "tool_id": step.tool_id,
                    "error": str(e),
                    "success": False
                })
                
                return ChainResult(
                    chain_id=chain_id,
                    success=False,
                    steps_results=steps_results,
                    total_duration_ms=(datetime.now() - start_time).total_seconds() * 1000,
                    error=f"Error at step {i}: {str(e)}"
                )
        
        total_duration = (datetime.now() - start_time).total_seconds() * 1000
        
        result = ChainResult(
            chain_id=chain_id,
            success=True,
            steps_results=steps_results,
            total_duration_ms=total_duration
        )
        
        # 保存历史
        self.execution_history.append(result)
        
        logger.info(f"Chain {chain_id} completed in {total_duration:.2f}ms")
        
        return result
    
    def _resolve_input_mapping(
        self,
        step: ChainStep,
        context: Dict[str, Any],
        previous_results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """解析输入映射"""
        
        params = step.params.copy()
        
        for target_field, source in step.input_mapping.items():
            # source 格式: "tool_id.field" 或 "field"
            if "." in source:
                parts = source.split(".")
                tool_id, field = parts[0], parts[1]
                
                # 从上下文中获取
                tool_result = context.get(f"{tool_id}_result", {})
                if isinstance(tool_result, dict):
                    params[target_field] = tool_result.get(field, context.get(source))
                else:
                    params[target_field] = context.get(source)
            else:
                # 直接从上下文获取
                params[target_field] = context.get(source)
        
        return params
    
    def _evaluate_condition(self, condition: str, context: Dict[str, Any]) -> bool:
        """评估条件"""
        
        # 简化版条件评估
        # 支持格式: "field == value", "field > value", "field exists"
        
        if "==" in condition:
            field, value = condition.split("==")
            field = field.strip()
            value = value.strip().strip("'\"")
            return context.get(field) == value
        elif ">" in condition:
            field, value = condition.split(">")
            field = field.strip()
            value = float(value.strip())
            return float(context.get(field, 0)) > value
        elif "exists" in condition:
            field = condition.replace("exists", "").strip()
            return field in context
        else:
            return bool(context.get(condition))
    
    def get_chain_info(self, chain_id: str) -> Optional[Dict[str, Any]]:
        """获取链信息"""
        
        if chain_id not in self.custom_chains:
            return None
        
        steps = self.custom_chains[chain_id]
        
        return {
            "chain_id": chain_id,
            "step_count": len(steps),
            "steps": [
                {
                    "step_id": s.step_id,
                    "tool_id": s.tool_id,
                    "params": s.params,
                    "condition": s.condition
                }
                for s in steps
            ]
        }
    
    def list_chains(self) -> List[Dict[str, str]]:
        """列出所有链"""
        
        chains = []
        
        # 预定义链
        for chain_id, chain_def in self.PREDEFINED_CHAINS.items():
            chains.append({
                "id": chain_id,
                "description": chain_def["description"],
                "type": "predefined"
            })
        
        # 自定义链
        for chain_id in self.custom_chains:
            if chain_id not in self.PREDEFINED_CHAINS:
                chains.append({
                    "id": chain_id,
                    "description": f"Custom chain with {len(self.custom_chains[chain_id])} steps",
                    "type": "custom"
                })
        
        return chains
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """获取执行统计"""
        
        if not self.execution_history:
            return {"total_executions": 0}
        
        total_duration = sum(r.total_duration_ms for r in self.execution_history)
        success_count = sum(1 for r in self.execution_history if r.success)
        
        return {
            "total_executions": len(self.execution_history),
            "success_rate": success_count / len(self.execution_history),
            "avg_duration_ms": total_duration / len(self.execution_history),
            "recent_chains": [r.chain_id for r in self.execution_history[-5:]]
        }
    
    def optimize_chain(self, chain_id: str, feedback: Dict[str, Any]) -> bool:
        """
        根据反馈优化链
        
        供自主学习模块调用
        """
        
        if chain_id not in self.custom_chains:
            return False
        
        # 分析反馈中的问题步骤
        problem_steps = feedback.get("problem_steps", [])
        
        for step_id in problem_steps:
            # 可以尝试:
            # 1. 替换工具
            # 2. 跳过步骤
            # 3. 修改参数
            logger.info(f"Optimizing step: {step_id}")
        
        return True
