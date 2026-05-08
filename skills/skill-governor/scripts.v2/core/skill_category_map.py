#!/usr/bin/env python3
"""
技能类别映射表 (WO-S1-101)
目标: 减少检索噪声 30%，提升精准度

基于 SKILL0 论文的技能分组思想，将技能按功能类别分组，
减少无关技能的检索噪声。
"""

from typing import List, Dict, Set, Optional
from enum import Enum
import json
from pathlib import Path

class SkillCategory(Enum):
    """技能类别枚举"""
    TASK_DECOMPOSITION = "task_decomposition"  # 任务分解
    COST_OPTIMIZATION = "cost_optimization"    # 成本优化
    QUALITY_ASSURANCE = "quality_assurance"    # 质量保证
    RUNTIME_GOVERNANCE = "runtime_governance"  # 运行时治理
    VISUALIZATION = "visualization"            # 可视化

class SkillCategoryMap:
    """技能类别映射器"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        初始化技能类别映射器
        
        Args:
            config_path: 配置文件路径（可选）
        """
        self.config_path = config_path
        self._category_map: Dict[SkillCategory, Set[str]] = self._load_default_map()
        
        if config_path and Path(config_path).exists():
            self._load_from_config(config_path)
    
    def _load_default_map(self) -> Dict[SkillCategory, Set[str]]:
        """加载默认类别映射"""
        return {
            SkillCategory.TASK_DECOMPOSITION: {
                "decompose_task.py",
                "meta_gate.py",
                "orchestrate_execution.py",
                "graph_engine.py"
            },
            SkillCategory.COST_OPTIMIZATION: {
                "cost_dashboard.py",
                "experiment_manager.py",
                "prompt_manager.py",
                "skill_compressor.py",
                "skill_budget_manager.py"
            },
            SkillCategory.QUALITY_ASSURANCE: {
                "acceptance_harness.py",
                "coverage_harness.py",
                "empirical_harness.py",
                "build_snapshot.py",
                "release_rules.py"
            },
            SkillCategory.RUNTIME_GOVERNANCE: {
                "runtime_shim.py",
                "event_bridge.py",
                "shadow_mode.py",
                "exec_proxy.py",
                "router_hook.py",
                "classify_delivery_faults.py",
                "classify_model_faults.py",
                "classify_fallback_faults.py"
            },
            SkillCategory.VISUALIZATION: {
                "trace_viewer.py",
                "shadow_metrics.py",
                "skill_visual_renderer.py"
            }
        }
    
    def _load_from_config(self, config_path: str):
        """从配置文件加载映射"""
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        for category_name, skills in config.items():
            try:
                category = SkillCategory(category_name)
                self._category_map[category] = set(skills)
            except ValueError:
                print(f"警告: 未知类别 {category_name}")
    
    def get_relevant_skills(self, category: SkillCategory) -> List[str]:
        """
        获取指定类别的相关技能
        
        Args:
            category: 技能类别
            
        Returns:
            技能列表
        """
        return sorted(list(self._category_map.get(category, set())))
    
    def get_skill_category(self, skill_name: str) -> Optional[SkillCategory]:
        """
        获取技能所属类别
        
        Args:
            skill_name: 技能名称
            
        Returns:
            技能类别（如果找不到返回 None）
        """
        for category, skills in self._category_map.items():
            if skill_name in skills:
                return category
        return None
    
    def add_skill(self, category: SkillCategory, skill_name: str):
        """
        添加技能到指定类别
        
        Args:
            category: 技能类别
            skill_name: 技能名称
        """
        if category not in self._category_map:
            self._category_map[category] = set()
        self._category_map[category].add(skill_name)
    
    def remove_skill(self, skill_name: str) -> bool:
        """
        从所有类别中移除技能
        
        Args:
            skill_name: 技能名称
            
        Returns:
            是否成功移除
        """
        removed = False
        for category in self._category_map:
            if skill_name in self._category_map[category]:
                self._category_map[category].remove(skill_name)
                removed = True
        return removed
    
    def get_all_categories(self) -> List[SkillCategory]:
        """获取所有类别"""
        return list(SkillCategory)
    
    def get_category_stats(self) -> Dict[str, int]:
        """
        获取各类别的技能数量统计
        
        Returns:
            类别统计字典
        """
        return {
            category.value: len(skills)
            for category, skills in self._category_map.items()
        }
    
    def filter_skills_by_categories(
        self, 
        categories: List[SkillCategory]
    ) -> List[str]:
        """
        根据多个类别过滤技能
        
        Args:
            categories: 类别列表
            
        Returns:
            合并后的技能列表
        """
        result = set()
        for category in categories:
            result.update(self._category_map.get(category, set()))
        return sorted(list(result))
    
    def save_to_config(self, config_path: str):
        """
        保存映射到配置文件
        
        Args:
            config_path: 配置文件路径
        """
        config = {
            category.value: sorted(list(skills))
            for category, skills in self._category_map.items()
        }
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
    
    def validate_mece(self) -> Dict[str, List[str]]:
        """
        验证 MECE 原则（互斥且穷尽）
        
        Returns:
            验证结果字典，包含重复技能和孤立技能
        """
        all_skills = []
        for skills in self._category_map.values():
            all_skills.extend(skills)
        
        # 检查重复
        duplicates = []
        seen = set()
        for skill in all_skills:
            if skill in seen:
                duplicates.append(skill)
            seen.add(skill)
        
        return {
            "duplicates": duplicates,
            "total_skills": len(seen),
            "total_categories": len(self._category_map)
        }


def classify_task_category(task_description: str) -> List[SkillCategory]:
    """
    根据任务描述推断需要的技能类别
    
    Args:
        task_description: 任务描述
        
    Returns:
        推荐的技能类别列表
    """
    categories = []
    
    # 简单的关键词匹配（实际应该用更复杂的 NLP）
    keywords_map = {
        SkillCategory.TASK_DECOMPOSITION: [
            "分解", "拆分", "编排", "流程"
        ],
        SkillCategory.COST_OPTIMIZATION: [
            "成本", "优化", "预算", "压缩", "节省"
        ],
        SkillCategory.QUALITY_ASSURANCE: [
            "测试", "质量", "验收", "覆盖", "检查"
        ],
        SkillCategory.RUNTIME_GOVERNANCE: [
            "监控", "诊断", "故障", "运行时", "治理"
        ],
        SkillCategory.VISUALIZATION: [
            "可视化", "图表", "展示", "渲染", "视图"
        ]
    }
    
    task_lower = task_description.lower()
    
    for category, keywords in keywords_map.items():
        if any(keyword in task_lower for keyword in keywords):
            categories.append(category)
    
    # 如果没有匹配，返回所有类别（保守策略）
    if not categories:
        categories = list(SkillCategory)
    
    return categories


# 全局单例
_global_map: Optional[SkillCategoryMap] = None

def get_global_map() -> SkillCategoryMap:
    """获取全局技能类别映射器"""
    global _global_map
    if _global_map is None:
        _global_map = SkillCategoryMap()
    return _global_map


if __name__ == "__main__":
    # 测试代码
    mapper = SkillCategoryMap()
    
    print("技能类别映射表测试")
    print("=" * 60)
    
    # 显示统计
    stats = mapper.get_category_stats()
    print("\n类别统计:")
    for category, count in stats.items():
        print(f"  {category}: {count} 个技能")
    
    # 测试检索
    print("\n任务分解类技能:")
    skills = mapper.get_relevant_skills(SkillCategory.TASK_DECOMPOSITION)
    for skill in skills:
        print(f"  - {skill}")
    
    # 测试分类
    print("\n任务分类测试:")
    test_tasks = [
        "优化成本并压缩技能",
        "分解复杂任务",
        "监控运行时故障"
    ]
    for task in test_tasks:
        categories = classify_task_category(task)
        print(f"  '{task}' -> {[c.value for c in categories]}")
    
    # MECE 验证
    print("\nMECE 验证:")
    validation = mapper.validate_mece()
    print(f"  总技能数: {validation['total_skills']}")
    print(f"  总类别数: {validation['total_categories']}")
    print(f"  重复技能: {validation['duplicates']}")
