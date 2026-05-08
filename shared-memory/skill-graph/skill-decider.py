#!/usr/bin/env python3
"""
AutoSkill-inspired 三路决策引擎
决策：Add / Merge / Discard

Usage:
    python3 skill-decider.py --input "用户纠正内容" --existing "现有技能列表"
"""

import json
import sys
import re
from pathlib import Path

TEMPLATES_DIR = Path(__file__).parent.parent / ".templates"
SKILLS_DIR = Path(__file__).parent / "skills"

def load_template():
    template_path = TEMPLATES_DIR / "skill-card-template.md"
    if template_path.exists():
        return template_path.read_text()
    return None

def load_existing_skills():
    """加载现有技能列表"""
    skills = []
    if SKILLS_DIR.exists():
        for f in SKILLS_DIR.glob("*.md"):
            content = f.read_text()
            # 提取版本号
            version_match = re.search(r'version:\s*v?(\d+\.\d+\.\d+)', content)
            version = version_match.group(1) if version_match else "0.1.0"
            # 提取标题
            title_match = re.search(r'#\s+(.+?)(?:\n|$)', content)
            title = title_match.group(1).strip() if title_match else f.stem
            skills.append({
                "file": f.name,
                "title": title,
                "version": version
            })
    return skills

def parse_input(user_input):
    """解析用户输入，提取关键模式"""
    # 简单关键词提取
    keywords = re.findall(r'[\w]+', user_input.lower())
    return {
        "keywords": keywords,
        "original": user_input
    }

def decision_maker(new_input, existing_skills):
    """
    三路决策：
    - Add: 全新能力
    - Merge: 同能力新版本
    - Discard: 噪声/一次性
    """
    parsed = parse_input(new_input)
    
    # 简单相似度判断（基于关键词重叠）
    max_overlap = 0
    best_match = None
    new_keywords_set = set(parsed["keywords"])
    
    for skill in existing_skills:
        skill_keywords = set(re.findall(r'[\w]+', skill["title"].lower()))
        overlap = len(new_keywords_set & skill_keywords)
        if overlap > max_overlap:
            max_overlap = overlap
            best_match = skill
    
    print(f"[DEBUG] max_overlap={max_overlap}, best_match={best_match['title'] if best_match else None}")
    
    # 决策逻辑
    if not existing_skills or max_overlap == 0:
        return {
            "decision": "Add",
            "reason": "全新能力，创建第一个技能",
            "target": None
        }
    elif max_overlap >= 2:
        return {
            "decision": "Merge",
            "reason": f"与现有技能 '{best_match['title']}' 相似，合并版本",
            "target": best_match
        }
    else:
        return {
            "decision": "Discard",
            "reason": "一次性噪声，不值得固化",
            "target": None
        }

def render_skill_card(name, description, trigger, behavior, source="用户纠正"):
    """渲染技能卡片"""
    template = load_template() or """---
title: {name}
description: {description}
version: v0.1.0
tags: [auto-generated]
agent: [all]
created: {created}
---

# 技能卡片：{name}

## 触发条件
{trigger}

## 行为规范
{behavior}
"""
    
    created = "2026-04-30"
    
    return template.format(
        name=name,
        description=description,
        trigger=trigger,
        behavior=behavior,
        source=source,
        created=created
    )

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="AutoSkill 三路决策引擎")
    parser.add_argument("--input", "-i", required=True, help="用户纠正/新输入内容")
    parser.add_argument("--name", "-n", help="技能名称（Add时必填）")
    parser.add_argument("--description", "-d", help="技能描述（Add时必填）")
    parser.add_argument("--trigger", "-t", help="触发条件（Add时必填）")
    parser.add_argument("--behavior", "-b", help="行为规范（Add时必填）")
    parser.add_argument("--list", "-l", action="store_true", help="列出现有技能")
    
    args = parser.parse_args()
    
    if args.list:
        skills = load_existing_skills()
        print(f"现有技能数: {len(skills)}")
        for s in skills:
            print(f"  - {s['title']} ({s['version']}) [{s['file']}]")
    else:
        existing = load_existing_skills()
        result = decision_maker(args.input, existing)
        
        print(f"\n🤖 三路决策结果")
        print(f"{'='*40}")
        print(f"决策: {result['decision']}")
        print(f"原因: {result['reason']}")
        
        if result['decision'] == "Add":
            print(f"\n📝 请提供技能详情:")
            print(f"   --name '技能名称'")
            print(f"   --description '一句话描述'")
            print(f"   --trigger '触发条件'")
            print(f"   --behavior '行为规范'")
        elif result['decision'] == "Merge":
            print(f"\n🔄 目标技能: {result['target']['title']}")
            print(f"   版本: {result['target']['version']}")
            print(f"   文件: {result['target']['file']}")
            print(f"\n下一步: 更新现有技能版本号")
        else:
            print(f"\n🗑️ 丢弃: 记入日志但不建技能")
