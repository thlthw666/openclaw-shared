#!/usr/bin/env python3
"""
技能类别映射表单元测试 (WO-S1-101)
"""

import unittest
import sys
import os
from pathlib import Path

# 添加 scripts.v2 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts.v2"))

from core.skill_category_map import (
    SkillCategoryMap,
    SkillCategory,
    classify_task_category,
    get_global_map
)


class TestSkillCategoryMap(unittest.TestCase):
    """技能类别映射表测试"""
    
    def setUp(self):
        """测试前准备"""
        self.mapper = SkillCategoryMap()
    
    def test_get_relevant_skills_task_decomposition(self):
        """测试获取任务分解类技能"""
        skills = self.mapper.get_relevant_skills(SkillCategory.TASK_DECOMPOSITION)
        self.assertIsInstance(skills, list)
        self.assertGreater(len(skills), 0)
        self.assertIn("decompose_task.py", skills)
    
    def test_get_relevant_skills_cost_optimization(self):
        """测试获取成本优化类技能"""
        skills = self.mapper.get_relevant_skills(SkillCategory.COST_OPTIMIZATION)
        self.assertIsInstance(skills, list)
        self.assertGreater(len(skills), 0)
        self.assertIn("cost_dashboard.py", skills)
    
    def test_get_relevant_skills_quality_assurance(self):
        """测试获取质量保证类技能"""
        skills = self.mapper.get_relevant_skills(SkillCategory.QUALITY_ASSURANCE)
        self.assertIsInstance(skills, list)
        self.assertGreater(len(skills), 0)
        self.assertIn("acceptance_harness.py", skills)
    
    def test_get_relevant_skills_runtime_governance(self):
        """测试获取运行时治理类技能"""
        skills = self.mapper.get_relevant_skills(SkillCategory.RUNTIME_GOVERNANCE)
        self.assertIsInstance(skills, list)
        self.assertGreater(len(skills), 0)
        self.assertIn("runtime_shim.py", skills)
    
    def test_get_relevant_skills_visualization(self):
        """测试获取可视化类技能"""
        skills = self.mapper.get_relevant_skills(SkillCategory.VISUALIZATION)
        self.assertIsInstance(skills, list)
        self.assertGreater(len(skills), 0)
        self.assertIn("trace_viewer.py", skills)
    
    def test_get_skill_category(self):
        """测试获取技能所属类别"""
        category = self.mapper.get_skill_category("decompose_task.py")
        self.assertEqual(category, SkillCategory.TASK_DECOMPOSITION)
        
        category = self.mapper.get_skill_category("cost_dashboard.py")
        self.assertEqual(category, SkillCategory.COST_OPTIMIZATION)
    
    def test_get_skill_category_not_found(self):
        """测试获取不存在的技能类别"""
        category = self.mapper.get_skill_category("nonexistent_skill.py")
        self.assertIsNone(category)
    
    def test_add_skill(self):
        """测试添加技能"""
        self.mapper.add_skill(SkillCategory.TASK_DECOMPOSITION, "new_skill.py")
        skills = self.mapper.get_relevant_skills(SkillCategory.TASK_DECOMPOSITION)
        self.assertIn("new_skill.py", skills)
    
    def test_remove_skill(self):
        """测试移除技能"""
        self.mapper.add_skill(SkillCategory.TASK_DECOMPOSITION, "temp_skill.py")
        removed = self.mapper.remove_skill("temp_skill.py")
        self.assertTrue(removed)
        
        skills = self.mapper.get_relevant_skills(SkillCategory.TASK_DECOMPOSITION)
        self.assertNotIn("temp_skill.py", skills)
    
    def test_get_all_categories(self):
        """测试获取所有类别"""
        categories = self.mapper.get_all_categories()
        self.assertEqual(len(categories), 5)
        self.assertIn(SkillCategory.TASK_DECOMPOSITION, categories)
        self.assertIn(SkillCategory.COST_OPTIMIZATION, categories)
        self.assertIn(SkillCategory.QUALITY_ASSURANCE, categories)
        self.assertIn(SkillCategory.RUNTIME_GOVERNANCE, categories)
        self.assertIn(SkillCategory.VISUALIZATION, categories)
    
    def test_get_category_stats(self):
        """测试获取类别统计"""
        stats = self.mapper.get_category_stats()
        self.assertIsInstance(stats, dict)
        self.assertEqual(len(stats), 5)
        
        for category, count in stats.items():
            self.assertIsInstance(count, int)
            self.assertGreater(count, 0)
    
    def test_filter_skills_by_categories(self):
        """测试按多个类别过滤技能"""
        categories = [
            SkillCategory.TASK_DECOMPOSITION,
            SkillCategory.COST_OPTIMIZATION
        ]
        skills = self.mapper.filter_skills_by_categories(categories)
        
        self.assertIsInstance(skills, list)
        self.assertGreater(len(skills), 0)
        self.assertIn("decompose_task.py", skills)
        self.assertIn("cost_dashboard.py", skills)
    
    def test_validate_mece(self):
        """测试 MECE 验证"""
        validation = self.mapper.validate_mece()
        
        self.assertIsInstance(validation, dict)
        self.assertIn("duplicates", validation)
        self.assertIn("total_skills", validation)
        self.assertIn("total_categories", validation)
        
        # 默认映射不应该有重复
        self.assertEqual(len(validation["duplicates"]), 0)
        self.assertGreater(validation["total_skills"], 0)
        self.assertEqual(validation["total_categories"], 5)
    
    def test_classify_task_category_decomposition(self):
        """测试任务分类 - 任务分解"""
        categories = classify_task_category("分解复杂任务")
        self.assertIn(SkillCategory.TASK_DECOMPOSITION, categories)
    
    def test_classify_task_category_cost(self):
        """测试任务分类 - 成本优化"""
        categories = classify_task_category("优化成本并压缩技能")
        self.assertIn(SkillCategory.COST_OPTIMIZATION, categories)
    
    def test_classify_task_category_quality(self):
        """测试任务分类 - 质量保证"""
        categories = classify_task_category("运行测试并检查覆盖率")
        self.assertIn(SkillCategory.QUALITY_ASSURANCE, categories)
    
    def test_classify_task_category_runtime(self):
        """测试任务分类 - 运行时治理"""
        categories = classify_task_category("监控运行时故障")
        self.assertIn(SkillCategory.RUNTIME_GOVERNANCE, categories)
    
    def test_classify_task_category_visualization(self):
        """测试任务分类 - 可视化"""
        categories = classify_task_category("渲染可视化图表")
        self.assertIn(SkillCategory.VISUALIZATION, categories)
    
    def test_classify_task_category_fallback(self):
        """测试任务分类 - 无匹配时返回所有类别"""
        categories = classify_task_category("一些随机任务")
        self.assertEqual(len(categories), 5)
    
    def test_global_map_singleton(self):
        """测试全局单例"""
        map1 = get_global_map()
        map2 = get_global_map()
        self.assertIs(map1, map2)


def run_tests():
    """运行所有测试"""
    suite = unittest.TestLoader().loadTestsFromTestCase(TestSkillCategoryMap)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 返回测试结果
    return result.wasSuccessful(), len(result.failures), len(result.errors)


if __name__ == "__main__":
    success, failures, errors = run_tests()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ 所有测试通过")
    else:
        print(f"❌ 测试失败: {failures} 个失败, {errors} 个错误")
    print("=" * 60)
    
    sys.exit(0 if success else 1)
