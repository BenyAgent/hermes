"""
Autonomous Learning - 自主学习模块

Hermes 的自我进化引擎

功能:
1. 自动爬取 MCP 最优实践
2. 每24小时分析调度数据
3. 自动调整调度规则
4. 自动适配新工具

版本: 1.0.0
日期: 2026-04-29
"""

import asyncio
import logging
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
import random

logger = logging.getLogger(__name__)


class AutonomousLearning:
    """
    自主学习引擎
    
    基于遗传算法的自我优化
    """
    
    # 学习周期 (小时)
    LEARNING_CYCLE_HOURS = 24
    
    # 遗传算法参数
    GA_PARAMS = {
        "population_size": 20,
        "generations": 10,
        "mutation_rate": 0.1,
        "crossover_rate": 0.7
    }
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """初始化自主学习模块"""
        
        self.config = config or {}
        
        # 调度日志接收队列
        self.log_queue: List[Dict[str, Any]] = []
        
        # 优化历史
        self.optimization_history: List[Dict[str, Any]] = []
        
        # 当前最优调度参数
        self.best_params = {
            "priority_weight": 0.4,
            "cost_weight": 0.3,
            "efficiency_weight": 0.3,
            "tool_priorities": {},
            "scene_weights": {}
        }
        
        # 上次分析时间
        self.last_analysis_time: Optional[datetime] = None
        
        # 自动学习任务
        self.learning_task: Optional[asyncio.Task] = None
        
        logger.info("Autonomous Learning module initialized")
    
    def receive_scheduling_log(self, log_entry: Dict[str, Any]):
        """接收调度日志"""
        self.log_queue.append(log_entry)
        
        # 保留最近 10000 条
        if len(self.log_queue) > 10000:
            self.log_queue = self.log_queue[-10000:]
    
    async def record_and_analyze(self, log_entry: Dict[str, Any]):
        """记录并分析单条日志"""
        
        self.receive_scheduling_log(log_entry)
        
        # 检查是否需要周期性分析
        if self._should_analyze():
            await self.run_periodic_analysis()
    
    def _should_analyze(self) -> bool:
        """检查是否应该进行分析"""
        
        if self.last_analysis_time is None:
            return True
        
        elapsed = datetime.now() - self.last_analysis_time
        return elapsed >= timedelta(hours=self.LEARNING_CYCLE_HOURS)
    
    async def run_periodic_analysis(self):
        """
        周期性分析调度数据
        
        每24小时调用一次
        """
        
        logger.info("Starting periodic analysis...")
        
        if len(self.log_queue) < 10:
            logger.warning("Not enough data for analysis (need at least 10 logs)")
            return
        
        # 1. 分析工具效能
        tool_effectiveness = self._analyze_tool_effectiveness()
        
        # 2. 分析场景适配
        scene_adaptation = self._analyze_scene_adaptation()
        
        # 3. 分析调度效率
        scheduling_efficiency = self._analyze_scheduling_efficiency()
        
        # 4. 遗传算法优化
        optimization_result = await self._genetic_optimization(
            tool_effectiveness,
            scene_adaptation,
            scheduling_efficiency
        )
        
        # 5. 更新调度规则
        self._apply_optimization(optimization_result)
        
        # 6. 自动发现新工具
        if self.config.get("自动适配新工具", True):
            await self._auto_discover_tools()
        
        self.last_analysis_time = datetime.now()
        
        # 保存分析结果
        self._save_analysis_result({
            "timestamp": datetime.now().isoformat(),
            "tool_effectiveness": tool_effectiveness,
            "scene_adaptation": scene_adaptation,
            "scheduling_efficiency": scheduling_efficiency,
            "optimization": optimization_result
        })
        
        logger.info("Periodic analysis completed")
    
    def _analyze_tool_effectiveness(self) -> Dict[str, float]:
        """分析工具效能"""
        
        tool_stats = {}
        
        for log in self.log_queue:
            tool = log.get("decision", {}).get("selected_tool", "unknown")
            success = log.get("result", {}).get("success", False)
            duration = log.get("result", {}).get("duration_ms", 2000)
            
            if tool not in tool_stats:
                tool_stats[tool] = {"success": 0, "total": 0, "total_duration": 0}
            
            tool_stats[tool]["total"] += 1
            if success:
                tool_stats[tool]["success"] += 1
            tool_stats[tool]["total_duration"] += duration
        
        # 计算效能分数
        effectiveness = {}
        for tool, stats in tool_stats.items():
            success_rate = stats["success"] / stats["total"] if stats["total"] > 0 else 0
            avg_duration = stats["total_duration"] / stats["total"] if stats["total"] > 0 else 2000
            
            # 效能 = 成功率 * 0.7 + 速度因子 * 0.3
            speed_factor = max(0, 1 - (avg_duration - 500) / 5000)
            effectiveness[tool] = success_rate * 0.7 + speed_factor * 0.3
        
        return effectiveness
    
    def _analyze_scene_adaptation(self) -> Dict[str, Dict[str, float]]:
        """分析场景适配"""
        
        scene_stats = {}
        
        for log in self.log_queue:
            scene = log.get("scene", "unknown")
            tool = log.get("decision", {}).get("selected_tool", "unknown")
            success = log.get("result", {}).get("success", False)
            
            if scene not in scene_stats:
                scene_stats[scene] = {}
            
            if tool not in scene_stats[scene]:
                scene_stats[scene][tool] = {"success": 0, "total": 0}
            
            scene_stats[scene][tool]["total"] += 1
            if success:
                scene_stats[scene][tool]["success"] += 1
        
        # 计算每个场景的工具适配度
        adaptation = {}
        for scene, tools in scene_stats.items():
            adaptation[scene] = {}
            for tool, stats in tools.items():
                rate = stats["success"] / stats["total"] if stats["total"] > 0 else 0
                adaptation[scene][tool] = rate
        
        return adaptation
    
    def _analyze_scheduling_efficiency(self) -> Dict[str, float]:
        """分析调度效率"""
        
        total_tasks = len(self.log_queue)
        success_tasks = sum(1 for log in self.log_queue if log.get("result", {}).get("success"))
        
        # 计算平均决策置信度
        confidences = [
            log.get("decision", {}).get("confidence", 0)
            for log in self.log_queue
        ]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        # 计算平均执行时间
        durations = [
            log.get("result", {}).get("duration_ms", 0)
            for log in self.log_queue
        ]
        avg_duration = sum(durations) / len(durations) if durations else 2000
        
        return {
            "success_rate": success_tasks / total_tasks if total_tasks > 0 else 0,
            "avg_confidence": avg_confidence,
            "avg_duration_ms": avg_duration
        }
    
    async def _genetic_optimization(
        self,
        tool_effectiveness: Dict[str, float],
        scene_adaptation: Dict[str, Dict[str, float]],
        scheduling_efficiency: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        遗传算法优化
        
        优化目标:
        1. 最大化工具效能
        2. 优化场景适配
        3. 提升调度效率
        """
        
        logger.info("Running genetic optimization...")
        
        # 简化版遗传算法
        # 实际应使用完整的 GA 实现
        
        best_fitness = 0
        best_params = self.best_params.copy()
        
        for gen in range(self.GA_PARAMS["generations"]):
            # 生成候选参数
            candidates = self._generate_candidates()
            
            for candidate in candidates:
                fitness = self._evaluate_fitness(
                    candidate,
                    tool_effectiveness,
                    scene_adaptation,
                    scheduling_efficiency
                )
                
                if fitness > best_fitness:
                    best_fitness = fitness
                    best_params = candidate.copy()
            
            # 进化
            best_params = self._evolve(best_params)
        
        return {
            "best_params": best_params,
            "best_fitness": best_fitness,
            "generations": self.GA_PARAMS["generations"]
        }
    
    def _generate_candidates(self) -> List[Dict[str, Any]]:
        """生成候选参数"""
        
        candidates = []
        
        for _ in range(self.GA_PARAMS["population_size"]):
            candidate = {
                "priority_weight": random.uniform(0.2, 0.6),
                "cost_weight": random.uniform(0.2, 0.4),
                "efficiency_weight": random.uniform(0.2, 0.4),
                "tool_priorities": {},
                "scene_weights": {}
            }
            
            # 确保权重和为1
            total = candidate["priority_weight"] + candidate["cost_weight"] + candidate["efficiency_weight"]
            candidate["priority_weight"] /= total
            candidate["cost_weight"] /= total
            candidate["efficiency_weight"] /= total
            
            candidates.append(candidate)
        
        return candidates
    
    def _evaluate_fitness(
        self,
        candidate: Dict[str, Any],
        tool_effectiveness: Dict[str, float],
        scene_adaptation: Dict[str, Dict[str, float]],
        scheduling_efficiency: Dict[str, float]
    ) -> float:
        """评估适应度"""
        
        fitness = 0.0
        
        # 1. 工具效能贡献
        for tool, effectiveness in tool_effectiveness.items():
            priority = candidate.get("tool_priorities", {}).get(tool, 0.5)
            fitness += effectiveness * priority
        
        # 2. 场景适配贡献
        for scene, tools in scene_adaptation.items():
            for tool, rate in tools.items():
                fitness += rate * 0.1
        
        # 3. 调度效率贡献
        fitness += scheduling_efficiency["success_rate"] * 2
        fitness += scheduling_efficiency["avg_confidence"]
        
        return fitness
    
    def _evolve(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """进化参数"""
        
        evolved = params.copy()
        
        # 变异
        if random.random() < self.GA_PARAMS["mutation_rate"]:
            mutations = ["priority_weight", "cost_weight", "efficiency_weight"]
            mutation_key = random.choice(mutations)
            evolved[mutation_key] = random.uniform(0.1, 0.6)
            
            # 重新归一化
            total = (evolved["priority_weight"] + 
                    evolved["cost_weight"] + 
                    evolved["efficiency_weight"])
            evolved["priority_weight"] /= total
            evolved["cost_weight"] /= total
            evolved["efficiency_weight"] /= total
        
        return evolved
    
    def _apply_optimization(self, optimization_result: Dict[str, Any]):
        """应用优化结果"""
        
        new_params = optimization_result["best_params"]
        
        # 更新最优参数
        self.best_params = new_params.copy()
        
        # 记录优化历史
        self.optimization_history.append({
            "timestamp": datetime.now().isoformat(),
            "fitness": optimization_result["best_fitness"],
            "params": new_params.copy()
        })
        
        # 保留最近 100 条历史
        if len(self.optimization_history) > 100:
            self.optimization_history = self.optimization_history[-100:]
        
        logger.info(f"Optimization applied: {new_params}")
    
    async def _auto_discover_tools(self):
        """自动发现并适配新工具"""
        
        logger.info("Auto-discovering new tools...")
        
        # 检查 skills 目录
        skills_dir = Path("c:/Users/Beny/.codebuddy/skills")
        
        discovered_tools = []
        
        for skill_dir in skills_dir.iterdir():
            if not skill_dir.is_dir():
                continue
            
            # 检查是否有 tools.py
            tools_py = skill_dir / "tools.py"
            if tools_py.exists():
                # 检查是否已注册
                # 这里的逻辑应该和 ToolRegistry 配合
                discovered_tools.append(skill_dir.name)
        
        if discovered_tools:
            logger.info(f"Discovered {len(discovered_tools)} potential new tools")
        
        return discovered_tools
    
    def _save_analysis_result(self, result: Dict[str, Any]):
        """保存分析结果"""
        
        log_dir = Path("c:/Users/Beny/.codebuddy/hermes/logs/scheduling_logs")
        log_dir.mkdir(parents=True, exist_ok=True)
        
        filename = f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = log_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Analysis result saved to {filepath}")
    
    def start_auto_learning(self):
        """启动自动学习"""
        
        if self.learning_task is None or self.learning_task.done():
            self.learning_task = asyncio.create_task(self._auto_learning_loop())
            logger.info("Auto-learning started")
    
    async def _auto_learning_loop(self):
        """自动学习循环"""
        
        while True:
            try:
                await asyncio.sleep(self.LEARNING_CYCLE_HOURS * 3600)
                await self.run_periodic_analysis()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Auto-learning error: {e}")
                await asyncio.sleep(3600)  # 出错后等待1小时重试
    
    def stop_auto_learning(self):
        """停止自动学习"""
        
        if self.learning_task:
            self.learning_task.cancel()
            self.learning_task = None
            logger.info("Auto-learning stopped")
    
    def get_learning_status(self) -> Dict[str, Any]:
        """获取学习状态"""
        
        return {
            "is_learning": self.learning_task is not None and not self.learning_task.done(),
            "log_queue_size": len(self.log_queue),
            "last_analysis": self.last_analysis_time.isoformat() if self.last_analysis_time else None,
            "optimization_count": len(self.optimization_history),
            "best_params": self.best_params.copy()
        }
    
    def export_knowledge(self) -> Dict[str, Any]:
        """导出知识"""
        
        return {
            "best_params": self.best_params,
            "optimization_history": self.optimization_history[-10:],  # 最近10条
            "exported_at": datetime.now().isoformat()
        }
