#!/usr/bin/env python3
"""
技能预算管理器 (WO-S1-103)
目标: 动态控制技能注入数量

基于 SKILL0 论文的预算管理思想，根据任务复杂度动态分配技能预算，
并根据成功率衰减预算（模拟课程学习）。
"""

from typing import Dict, Optional
from enum import Enum
import json
from pathlib import Path


class TaskComplexity(Enum):
    """任务复杂度枚举"""
    SIMPLE = "simple"      # 简单任务
    MEDIUM = "medium"      # 中等任务
    COMPLEX = "complex"    # 复杂任务


class SkillBudgetManager:
    """技能预算管理器"""
    
    # 默认预算配置
    DEFAULT_BUDGETS = {
        TaskComplexity.SIMPLE: 3,
        TaskComplexity.MEDIUM: 6,
        TaskComplexity.COMPLEX: 10
    }
    
    # 最小预算（防止过度撤除）
    MIN_BUDGET = 1
    
    def __init__(self, config_path: Optional[str] = None):
        """
        初始化预算管理器
        
        Args:
            config_path: 配置文件路径（可选）
        """
        self.budgets = self.DEFAULT_BUDGETS.copy()
        self.history = []
        
        if config_path and Path(config_path).exists():
            self._load_config(config_path)
    
    def _load_config(self, config_path: str):
        """从配置文件加载预算"""
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        for complexity_name, budget in config.items():
            try:
                complexity = TaskComplexity(complexity_name)
                self.budgets[complexity] = budget
            except ValueError:
                print(f"警告: 未知复杂度 {complexity_name}")
    
    def allocate_budget(self, complexity: TaskComplexity) -> int:
        """
        根据任务复杂度分配预算
        
        Args:
            complexity: 任务复杂度
            
        Returns:
            技能预算数量
        """
        return self.budgets.get(complexity, self.DEFAULT_BUDGETS[TaskComplexity.MEDIUM])
    
    def decay_budget(
        self, 
        current_budget: int, 
        success_rate: float,
        decay_factor: float = 0.1
    ) -> int:
        """
        根据成功率衰减预算（模拟 SKILL0 线性衰减）
        
        Args:
            current_budget: 当前预算
            success_rate: 成功率（0-1）
            decay_factor: 衰减因子（0-1）
            
        Returns:
            衰减后的预算
        """
        # SKILL0 线性衰减公式：M^(s) = ⌈N · (N_S - s) / (N_S - 1)⌉
        # 简化版：如果成功率高，则减少预算
        if success_rate >= 0.9:
            # 高成功率：减少预算
            new_budget = max(
                self.MIN_BUDGET,
                int(current_budget * (1 - decay_factor))
            )
        elif success_rate >= 0.7:
            # 中等成功率：保持预算
            new_budget = current_budget
        else:
            # 低成功率：增加预算
            new_budget = min(
                self.DEFAULT_BUDGETS[TaskComplexity.COMPLEX],
                int(current_budget * (1 + decay_factor))
            )
        
        return new_budget
    
    def estimate_complexity(
        self, 
        estimated_tool_calls: Optional[int] = None,
        estimated_minutes: Optional[int] = None,
        task_description: Optional[str] = None
    ) -> TaskComplexity:
        """
        估算任务复杂度
        
        Args:
            estimated_tool_calls: 预估工具调用次数
            estimated_minutes: 预估执行时间（分钟）
            task_description: 任务描述
            
        Returns:
            任务复杂度
        """
        # 基于工具调用次数
        if estimated_tool_calls is not None:
            if estimated_tool_calls <= 3:
                return TaskComplexity.SIMPLE
            elif estimated_tool_calls <= 8:
                return TaskComplexity.MEDIUM
            else:
                return TaskComplexity.COMPLEX
        
        # 基于预估时间
        if estimated_minutes is not None:
            if estimated_minutes <= 5:
                return TaskComplexity.SIMPLE
            elif estimated_minutes <= 15:
                return TaskComplexity.MEDIUM
            else:
                return TaskComplexity.COMPLEX
        
        # 基于任务描述（简单关键词匹配）
        if task_description:
            desc_lower = task_description.lower()
            
            # 复杂任务关键词
            complex_keywords = ["复杂", "多步", "集成", "全面", "深度"]
            if any(kw in desc_lower for kw in complex_keywords):
                return TaskComplexity.COMPLEX
            
            # 简单任务关键词
            simple_keywords = ["简单", "快速", "单一", "查询", "获取"]
            if any(kw in desc_lower for kw in simple_keywords):
                return TaskComplexity.SIMPLE
        
        # 默认中等复杂度
        return TaskComplexity.MEDIUM
    
    def record_execution(
        self, 
        complexity: TaskComplexity, 
        budget_used: int,
        success: bool
    ):
        """
        记录执行历史
        
        Args:
            complexity: 任务复杂度
            budget_used: 使用的预算
            success: 是否成功
        """
        self.history.append({
            "complexity": complexity.value,
            "budget_used": budget_used,
            "success": success
        })
    
    def get_success_rate(
        self, 
        complexity: Optional[TaskComplexity] = None,
        recent_n: int = 100
    ) -> float:
        """
        获取成功率
        
        Args:
            complexity: 指定复杂度（None 则统计全部）
            recent_n: 统计最近 N 次
            
        Returns:
            成功率（0-1）
        """
        if not self.history:
            return 0.0
        
        # 过滤历史记录
        filtered = self.history[-recent_n:]
        if complexity:
            filtered = [
                h for h in filtered 
                if h["complexity"] == complexity.value
            ]
        
        if not filtered:
            return 0.0
        
        success_count = sum(1 for h in filtered if h["success"])
        return success_count / len(filtered)
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        if not self.history:
            return {
                "total_executions": 0,
                "overall_success_rate": 0.0,
                "by_complexity": {}
            }
        
        stats = {
            "total_executions": len(self.history),
            "overall_success_rate": self.get_success_rate(),
            "by_complexity": {}
        }
        
        for complexity in TaskComplexity:
            rate = self.get_success_rate(complexity)
            stats["by_complexity"][complexity.value] = {
                "success_rate": rate,
                "budget": self.budgets[complexity]
            }
        
        return stats
    
    def save_config(self, config_path: str):
        """保存配置到文件"""
        config = {
            complexity.value: budget
            for complexity, budget in self.budgets.items()
        }
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)


# 全局单例
_global_manager: Optional[SkillBudgetManager] = None

def get_global_manager() -> SkillBudgetManager:
    """获取全局预算管理器"""
    global _global_manager
    if _global_manager is None:
        _global_manager = SkillBudgetManager()
    return _global_manager


if __name__ == "__main__":
    # 测试代码
    manager = SkillBudgetManager()
    
    print("技能预算管理器测试")
    print("=" * 60)
    
    # 测试预算分配
    print("\n预算分配:")
    for complexity in TaskComplexity:
        budget = manager.allocate_budget(complexity)
        print(f"  {complexity.value}: {budget} 个技能")
    
    # 测试复杂度估算
    print("\n复杂度估算:")
    test_cases = [
        (2, None, "简单查询"),
        (5, None, "中等任务"),
        (12, None, "复杂集成")
    ]
    for tool_calls, minutes, desc in test_cases:
        complexity = manager.estimate_complexity(tool_calls, minutes, desc)
        print(f"  工具调用={tool_calls}, 描述='{desc}' -> {complexity.value}")
    
    # 测试预算衰减
    print("\n预算衰减:")
    current_budget = 10
    for success_rate in [0.95, 0.8, 0.6]:
        new_budget = manager.decay_budget(current_budget, success_rate)
        print(f"  成功率={success_rate:.0%}, 预算: {current_budget} -> {new_budget}")
    
    # 模拟执行历史
    print("\n模拟执行:")
    for i in range(10):
        complexity = TaskComplexity.SIMPLE if i % 3 == 0 else TaskComplexity.MEDIUM
        budget = manager.allocate_budget(complexity)
        success = i % 4 != 0  # 75% 成功率
        manager.record_execution(complexity, budget, success)
    
    # 显示统计
    print("\n统计信息:")
    stats = manager.get_stats()
    print(f"  总执行次数: {stats['total_executions']}")
    print(f"  总体成功率: {stats['overall_success_rate']:.0%}")
    print("\n  按复杂度:")
    for complexity, data in stats["by_complexity"].items():
        print(f"    {complexity}: 成功率={data['success_rate']:.0%}, 预算={data['budget']}")
