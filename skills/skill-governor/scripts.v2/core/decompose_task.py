#!/usr/bin/env python3
"""
Task Decomposition: 任务分解
职责: 把复杂任务拆成可执行工单
"""

import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

def decompose_task(task_description: str, estimated_steps: int) -> dict:
    """任务分解为工单列表"""
    
    # 简单分解逻辑（实际应该用 LLM）
    workorders = []
    
    # 默认工单模板
    base_tokens_per_step = 5000
    
    for i in range(estimated_steps):
        wo = {
            "id": f"wo_{i+1:03d}",
            "goal": f"步骤 {i+1}",
            "skill": "auto",  # 自动选择
            "estimated_tokens": base_tokens_per_step,
            "checkpoint": True if (i+1) % 2 == 0 else False,  # 每2步一个 checkpoint
            "status": "pending"
        }
        workorders.append(wo)
    
    total_tokens = sum(wo["estimated_tokens"] for wo in workorders)
    compression_points = [wo["id"] for wo in workorders if wo["checkpoint"]]
    
    task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    return {
        "task_id": task_id,
        "workorders": workorders,
        "total_estimated_tokens": total_tokens,
        "compression_points": compression_points,
        "created_at": datetime.now().isoformat()
    }

def main():
    parser = argparse.ArgumentParser(description="Task Decomposition: 任务分解")
    parser.add_argument("--task", required=True, help="任务描述")
    parser.add_argument("--steps", type=int, required=True, help="预估步骤数")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")
    
    args = parser.parse_args()
    
    result = decompose_task(args.task, args.steps)
    
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"任务 ID: {result['task_id']}")
        print(f"工单数量: {len(result['workorders'])}")
        print(f"总预估 Token: {result['total_estimated_tokens']}")
        print(f"压缩点: {', '.join(result['compression_points'])}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
