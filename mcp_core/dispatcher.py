"""
Dispatcher - 调度引擎

三维决策调度: 场景优先级 + 成本最优 + 效率最高

版本: 1.0.0
日期: 2026-04-29
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass

from .tool_registry import ToolRegistry

logger = logging.getLogger(__name__)


@dataclass
class SchedulingDecision:
    """调度决策"""
    selected_tool: str
    confidence: float
    reasoning: str
    alternative_tools: List[str]
    estimated_cost: int
    estimated_time_ms: int
    priority_score: float
    cost_score: float
    efficiency_score: float


class Dispatcher:
    """
    调度引擎
    
    三维决策:
    1. 场景优先级 (40%)
    2. 成本最优 (30%)
    3. 效率最高 (30%)
    """
    
    # 场景优先级映射
    SCENE_PRIORITIES = {
        "紧急查询": 10,
        "图像生成": 7,
        "文档处理": 6,
        "网页抓取": 8,
        "自我进化": 3,
        "常规任务": 5
    }
    
    # 权重配置
    WEIGHTS = {
        "priority": 0.4,
        "cost": 0.3,
        "efficiency": 0.3
    }
    
    # 工具场景适配映射
    TOOL_SCENE_AFFINITY = {
        "紧急查询": ["tavily_search", "jina_reader", "duckduckgo_search"],
        "图像生成": ["image_generator", "dalle", "stable_diffusion"],
        "文档处理": ["pandoc_convert", "marker_pdf"],
        "网页抓取": ["jina_reader", "scrapling", "camoufox", "crawl4ai"],
        "自我进化": ["self_optimize", "learn_from_logs"],
        "常规任务": ["tavily_search", "jina_reader"]
    }
    
    def __init__(self, tool_registry: ToolRegistry):
        """初始化调度器"""
        
        self.registry = tool_registry
        self.decision_history: List[Dict[str, Any]] = []
        
        logger.info("Dispatcher initialized with 3D scheduling")
    
    async def decide(
        self,
        task_name: str,
        arguments: Dict[str, Any],
        scene: str
    ) -> SchedulingDecision:
        """
        三维调度决策
        
        Args:
            task_name: 任务名称
            arguments: 任务参数
            scene: 识别出的场景
        
        Returns:
            SchedulingDecision: 调度决策
        """
        
        # 1. 获取候选工具
        candidates = self._get_candidate_tools(scene, task_name)
        
        if not candidates:
            logger.warning(f"No candidates for task: {task_name}")
            return SchedulingDecision(
                selected_tool="tavily_search",  # 默认兜底
                confidence=0.5,
                reasoning="无匹配工具，使用默认搜索",
                alternative_tools=[],
                estimated_cost=3,
                estimated_time_ms=1000,
                priority_score=0,
                cost_score=0,
                efficiency_score=0
            )
        
        # 2. 计算三维分数
        scores = []
        for tool_id in candidates:
            priority_score = self._calc_priority_score(tool_id, scene)
            cost_score = self._calc_cost_score(tool_id)
            efficiency_score = self._calc_efficiency_score(tool_id)
            
            # 综合分数
            total_score = (
                priority_score * self.WEIGHTS["priority"] +
                cost_score * self.WEIGHTS["cost"] +
                efficiency_score * self.WEIGHTS["efficiency"]
            )
            
            tool_info = self.registry.get_tool(tool_id)
            
            scores.append({
                "tool_id": tool_id,
                "priority_score": priority_score,
                "cost_score": cost_score,
                "efficiency_score": efficiency_score,
                "total_score": total_score,
                "estimated_cost": tool_info.get("cost", 5) if tool_info else 5,
                "estimated_time_ms": tool_info.get("avg_time_ms", 2000) if tool_info else 2000,
                "description": tool_info.get("description", "") if tool_info else ""
            })
        
        # 3. 排序选择
        scores.sort(key=lambda x: x["total_score"], reverse=True)
        
        best = scores[0]
        alternatives = [s["tool_id"] for s in scores[1:4]]  # 前3个备选
        
        # 4. 记录决策
        decision = SchedulingDecision(
            selected_tool=best["tool_id"],
            confidence=best["total_score"],
            reasoning=self._generate_reasoning(best, scene),
            alternative_tools=alternatives,
            estimated_cost=best["estimated_cost"],
            estimated_time_ms=best["estimated_time_ms"],
            priority_score=best["priority_score"],
            cost_score=best["cost_score"],
            efficiency_score=best["efficiency_score"]
        )
        
        # 保存历史
        self.decision_history.append({
            "timestamp": datetime.now().isoformat(),
            "task": task_name,
            "scene": scene,
            "decision": decision
        })
        
        logger.info(f"Scheduling decision: {decision.selected_tool} "
                   f"(confidence: {decision.confidence:.2f})")
        
        return decision
    
    def _get_candidate_tools(self, scene: str, task_name: str) -> List[str]:
        """获取候选工具"""
        
        # 按场景获取候选
        candidates = self.TOOL_SCENE_AFFINITY.get(scene, [])
        
        # 如果没有特定匹配，返回同类别工具
        if not candidates:
            tool_category = self._infer_category(task_name)
            if tool_category:
                category_tools = self.registry.get_tools_by_category(tool_category)
                candidates = [t["id"] for t in category_tools]
        
        # 过滤不存在的工具
        candidates = [c for c in candidates if c in self.registry.get_all_tools()]
        
        return candidates if candidates else list(self.registry.get_all_tools().keys())[:3]
    
    def _infer_category(self, task_name: str) -> Optional[str]:
        """从任务名推断类别"""
        task_lower = task_name.lower()
        
        keywords = {
            "抓取": ["scrape", "crawl", "fetch", "read", "抓取"],
            "搜索": ["search", "query", "find", "search", "搜索"],
            "文档": ["convert", "pdf", "docx", "markdown", "转换"],
            "表达": ["speak", "voice", "audio", "语音"],
            "进化": ["learn", "optimize", "improve", "进化"]
        }
        
        for category, words in keywords.items():
            if any(w in task_lower for w in words):
                return category
        
        return None
    
    def _calc_priority_score(self, tool_id: str, scene: str) -> float:
        """计算优先级分数"""
        
        tool = self.registry.get_tool(tool_id)
        if not tool:
            return 0.0
        
        # 工具基础优先级
        base_priority = tool.get("priority", 5)
        
        # 场景适配加成
        scene_bonus = 0
        scene_tools = self.TOOL_SCENE_AFFINITY.get(scene, [])
        if tool_id in scene_tools:
            scene_bonus = 2
        
        # 场景基础优先级
        scene_priority = self.SCENE_PRIORITIES.get(scene, 5)
        
        # 综合计算 (0-10)
        score = (base_priority + scene_bonus + scene_priority) / 3
        
        return min(score / 10, 1.0)  # 归一化到 0-1
    
    def _calc_cost_score(self, tool_id: str) -> float:
        """计算成本分数 (越低越好，取反)"""
        
        tool = self.registry.get_tool(tool_id)
        if not tool:
            return 0.0
        
        cost = tool.get("cost", 5)
        
        # 成本越低分数越高
        # 假设最大成本为 10
        score = 1 - (cost / 10)
        
        return max(score, 0.1)  # 最小不低于 0.1
    
    def _calc_efficiency_score(self, tool_id: str) -> float:
        """计算效率分数"""
        
        # 使用注册表的效率计算
        efficiency = self.registry._calculate_efficiency(tool_id)
        
        # 归一化到 0-1
        # 假设最大效率为 1.0
        return min(efficiency, 1.0)
    
    def _generate_reasoning(self, best: Dict[str, Any], scene: str) -> str:
        """生成决策理由"""
        
        reasons = []
        
        # 优先级理由
        if best["priority_score"] > 0.7:
            reasons.append(f"高优先级适配场景「{scene}」")
        
        # 成本理由
        if best["cost_score"] > 0.7:
            reasons.append("成本最优")
        elif best["cost_score"] > 0.5:
            reasons.append("成本合理")
        
        # 效率理由
        if best["efficiency_score"] > 0.7:
            reasons.append("高效率执行")
        
        # 综合理由
        if best["total_score"] > 0.7:
            reasons.append("综合评分最优")
        elif best["total_score"] > 0.5:
            reasons.append("综合评分良好")
        
        return "，".join(reasons) if reasons else "默认选择"
    
    def get_decision_stats(self) -> Dict[str, Any]:
        """获取调度统计"""
        
        if not self.decision_history:
            return {"total_decisions": 0}
        
        scene_count = {}
        tool_count = {}
        confidence_avg = 0
        
        for entry in self.decision_history:
            decision = entry["decision"]
            
            # 场景统计
            scene = entry["scene"]
            scene_count[scene] = scene_count.get(scene, 0) + 1
            
            # 工具统计
            tool = decision.selected_tool
            tool_count[tool] = tool_count.get(tool, 0) + 1
            
            # 置信度
            confidence_avg += decision.confidence
        
        return {
            "total_decisions": len(self.decision_history),
            "scene_distribution": scene_count,
            "tool_usage": tool_count,
            "avg_confidence": confidence_avg / len(self.decision_history)
        }
    
    def optimize_weights(self, feedback_data: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        根据反馈优化权重 (遗传算法接口)
        
        供自主学习模块调用
        """
        
        # 简化版优化逻辑
        # 实际应使用遗传算法或强化学习
        
        if not feedback_data:
            return self.WEIGHTS.copy()
        
        # 分析反馈
        priority_success = sum(1 for f in feedback_data if f.get("priority_correct"))
        cost_success = sum(1 for f in feedback_data if f.get("cost_correct"))
        efficiency_success = sum(1 for f in feedback_data if f.get("efficiency_correct"))
        
        total = len(feedback_data)
        
        # 重新分配权重
        new_weights = {
            "priority": priority_success / total if total > 0 else 0.33,
            "cost": cost_success / total if total > 0 else 0.33,
            "efficiency": efficiency_success / total if total > 0 else 0.33
        }
        
        # 归一化
        total_weight = sum(new_weights.values())
        if total_weight > 0:
            new_weights = {k: v / total_weight for k, v in new_weights.items()}
        
        self.WEIGHTS = new_weights
        
        logger.info(f"Weights optimized: {new_weights}")
        
        return new_weights
