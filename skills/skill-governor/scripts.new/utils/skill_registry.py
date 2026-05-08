#!/usr/bin/env python3
"""
Skill Registry: 技能注册表
职责: 维护技能清单，支持快速查询和匹配
"""

import sys
import json
import argparse
from pathlib import Path
from typing import List, Dict

# 技能注册表（从实际安装的技能中提取）
SKILL_REGISTRY = {
    "feishu-bitable": {
        "category": "data",
        "capabilities": ["create_table", "query_records", "update_records", "batch_operations"],
        "complexity": "medium",
        "avg_tokens": 8000
    },
    "feishu-calendar": {
        "category": "scheduling",
        "capabilities": ["create_event", "query_events", "manage_attendees", "check_availability"],
        "complexity": "medium",
        "avg_tokens": 6000
    },
    "feishu-task": {
        "category": "task_management",
        "capabilities": ["create_task", "query_tasks", "update_task", "manage_tasklist"],
        "complexity": "low",
        "avg_tokens": 5000
    },
    "deep-research": {
        "category": "research",
        "capabilities": ["multi_source_search", "parallel_analysis", "report_generation"],
        "complexity": "high",
        "avg_tokens": 50000
    },
    "stock-analysis": {
        "category": "analysis",
        "capabilities": ["stock_data", "technical_analysis", "report_generation"],
        "complexity": "high",
        "avg_tokens": 30000
    },
    "moonkite-maliang": {
        "category": "content_generation",
        "capabilities": ["prompt_generation", "image_generation", "style_guidance"],
        "complexity": "medium",
        "avg_tokens": 10000
    },
    "agent-reach": {
        "category": "web_interaction",
        "capabilities": ["web_search", "platform_interaction", "content_extraction"],
        "complexity": "medium",
        "avg_tokens": 12000
    },
    "baoyu-image-gen": {
        "category": "content_generation",
        "capabilities": ["text_to_image", "batch_generation", "multi_provider"],
        "complexity": "low",
        "avg_tokens": 3000
    }
}

def query_skills(query: str = None, category: str = None, capability: str = None) -> List[Dict]:
    """查询技能"""
    
    results = []
    
    for skill_name, skill_info in SKILL_REGISTRY.items():
        match = True
        
        if category and skill_info["category"] != category:
            match = False
        
        if capability and capability not in skill_info["capabilities"]:
            match = False
        
        if query:
            query_lower = query.lower()
            if not (query_lower in skill_name.lower() or 
                   query_lower in skill_info["category"].lower() or
                   any(query_lower in cap.lower() for cap in skill_info["capabilities"])):
                match = False
        
        if match:
            results.append({
                "name": skill_name,
                **skill_info
            })
    
    return results

def get_skill_info(skill_name: str) -> Dict:
    """获取技能详情"""
    
    if skill_name not in SKILL_REGISTRY:
        return {"error": "skill_not_found"}
    
    return {
        "name": skill_name,
        **SKILL_REGISTRY[skill_name]
    }

def main():
    parser = argparse.ArgumentParser(description="Skill Registry: 技能注册表")
    parser.add_argument("--action", required=True, choices=["query", "get", "list"], help="操作类型")
    parser.add_argument("--skill", help="技能名称")
    parser.add_argument("--query", help="查询关键词")
    parser.add_argument("--category", help="分类过滤")
    parser.add_argument("--capability", help="能力过滤")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")
    
    args = parser.parse_args()
    
    if args.action == "query":
        results = query_skills(args.query, args.category, args.capability)
        
        if args.json:
            print(json.dumps(results, ensure_ascii=False, indent=2))
        else:
            print(f"找到 {len(results)} 个技能:")
            for skill in results:
                print(f"  - {skill['name']} ({skill['category']}) - {skill['complexity']} complexity")
    
    elif args.action == "get":
        if not args.skill:
            print("错误: get 需要 --skill", file=sys.stderr)
            return 1
        
        info = get_skill_info(args.skill)
        
        if args.json:
            print(json.dumps(info, ensure_ascii=False, indent=2))
        else:
            if "error" in info:
                print(f"错误: {info['error']}")
            else:
                print(f"技能: {info['name']}")
                print(f"分类: {info['category']}")
                print(f"复杂度: {info['complexity']}")
                print(f"平均 Token: {info['avg_tokens']}")
                print(f"能力: {', '.join(info['capabilities'])}")
    
    elif args.action == "list":
        results = list(SKILL_REGISTRY.keys())
        
        if args.json:
            print(json.dumps(results, ensure_ascii=False, indent=2))
        else:
            print(f"已注册技能 ({len(results)}):")
            for skill in results:
                print(f"  - {skill}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
