#!/usr/bin/env python3
"""
脚本功能分类器
分析所有脚本，按功能分类
"""

import os
from pathlib import Path
from collections import defaultdict

SCRIPTS_DIR = Path("/root/.openclaw/workspace-tech-explorer-agent/skills/skill-governor/scripts")

# 功能分类规则（基于文件名模式）
CATEGORIES = {
    "任务管理": ["closeout", "task", "workorder"],
    "故障诊断": ["classify", "diagnose", "fault"],
    "执行编排": ["execution", "orchestrate", "chain", "dispatcher"],
    "运行时劫持": ["hook", "pilot", "rtk", "runtime", "patch"],
    "测试验收": ["smoke", "acceptance", "harness", "test"],
    "同步检查": ["sync", "checklist"],
    "规则管理": ["rule", "snapshot", "release", "rollback"],
    "监控指标": ["metrics", "shadow", "dashboard"],
    "进化学习": ["evolution", "reflect", "promote"],
    "状态记录": ["record", "state", "ledger"],
    "路由调度": ["route", "gate", "discover"],
    "工具辅助": ["feishu", "snip", "batch", "verifier", "compiler"],
    "其他": []
}

def classify_script(filename: str) -> str:
    """根据文件名判断分类"""
    name_lower = filename.lower()
    
    for category, patterns in CATEGORIES.items():
        if category == "其他":
            continue
        for pattern in patterns:
            if pattern in name_lower:
                return category
    
    return "其他"

def analyze_scripts():
    """分析所有脚本"""
    
    scripts = list(SCRIPTS_DIR.glob("*.py"))
    
    categorized = defaultdict(list)
    
    for script in scripts:
        category = classify_script(script.name)
        categorized[category].append(script.name)
    
    # 输出分类结果
    print("=" * 80)
    print("Skill-Governor 脚本功能分类")
    print("=" * 80)
    print(f"\n总脚本数: {len(scripts)}\n")
    
    for category in sorted(CATEGORIES.keys()):
        if category not in categorized:
            continue
        
        scripts_in_cat = sorted(categorized[category])
        print(f"\n【{category}】({len(scripts_in_cat)} 个)")
        print("-" * 80)
        for script in scripts_in_cat:
            print(f"  - {script}")
    
    # 统计
    print("\n" + "=" * 80)
    print("分类统计")
    print("=" * 80)
    for category in sorted(CATEGORIES.keys()):
        count = len(categorized.get(category, []))
        if count > 0:
            print(f"{category:12s}: {count:3d} 个")
    
    return categorized

if __name__ == "__main__":
    analyze_scripts()
