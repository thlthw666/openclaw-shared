#!/usr/bin/env python3
"""
Meta-Gate: 任务接入判断
职责: 判断任务是否需要进入 Governor，预估 token/成本/时长
"""

import sys
import json
import argparse
from pathlib import Path

def estimate_complexity(task_description: str) -> dict:
    """预估任务复杂度"""
    # 简单启发式规则
    steps = task_description.count('然后') + task_description.count('接着') + task_description.count('再')
    steps = max(steps, len(task_description) // 100)  # 每100字至少1步
    
    # Token 预估（粗略）
    estimated_tokens = len(task_description) * 2 * steps * 1000  # 每步约2k tokens
    
    # 成本预估（基于 claude-opus-4-6: $15/1M input, $75/1M output）
    estimated_cost = (estimated_tokens * 15 / 1_000_000) + (estimated_tokens * 0.2 * 75 / 1_000_000)
    
    # 推荐模型
    if estimated_tokens < 10000:
        recommended_model = "sixmq/gpt-5.4-mini"
    elif estimated_tokens < 50000:
        recommended_model = "codexapis/gpt-5.4"
    else:
        recommended_model = "ccvibe/claude-opus-4-6"
    
    return {
        "mode": "governor" if steps >= 3 else "direct",
        "estimated_steps": steps,
        "estimated_tokens": estimated_tokens,
        "estimated_cost": round(estimated_cost, 4),
        "recommended_model": recommended_model,
        "compression_strategy": "checkpoint_based" if steps >= 5 else "none"
    }

def main():
    parser = argparse.ArgumentParser(description="Meta-Gate: 任务接入判断")
    parser.add_argument("--task", required=True, help="任务描述")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")
    
    args = parser.parse_args()
    
    result = estimate_complexity(args.task)
    
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"模式: {result['mode']}")
        print(f"预估步骤: {result['estimated_steps']}")
        print(f"预估 Token: {result['estimated_tokens']}")
        print(f"预估成本: ${result['estimated_cost']}")
        print(f"推荐模型: {result['recommended_model']}")
        print(f"压缩策略: {result['compression_strategy']}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
