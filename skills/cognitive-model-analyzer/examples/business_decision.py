#!/usr/bin/env python3
"""
商业决策分析示例
使用1234认知模型分析商业问题
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from cognitive_analyzer import CognitiveModelAnalyzer

def analyze_business_decision():
    """分析商业决策示例"""
    analyzer = CognitiveModelAnalyzer()
    
    # 示例1: 技术选型决策
    tech_decision = "是否应该从Vue迁移到React？
    
    print("🎯 示例1: 技术选型决策")
    print("=" * 50)
    result = analyzer.analyze_1234(tech_decision, "公司现有Vue技术栈")
    
    # 打印关键分析结果
    print("💡 第一性原理:")
    first_principle = result['1_first_principles']
    print(f"思维模式: {first_principle['思维模式']}")
    
    if '能量守恒定律' in first_principle:
        print(f"能量平衡: {first_principle['能量守恒定律']['应用']}")
    
    print("\n🔄 矛盾分析:")
    contradiction = result['2_contradiction']
    print(f"核心冲突: {contradiction['核心矛盾识别']['主要矛盾']}")
    
    print("\n🌐 三才分析:")
    three_elements = result['3_three_elements']
    print(f"时间趋势: {three_elements['天：时间趋势与周期规律']['关键指标'][0]}")
    print(f"环境因素: {three_elements['地：环境条件与空间因素']['分析重点'][0]}")
    
    print("\n" + "="*50)

if __name__ == "__main__":
    analyze_business_decision()