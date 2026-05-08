#!/usr/bin/env python3
"""
Execution Orchestration: 执行编排
职责: 按工单顺序调度，复用现有系统（长任务技能、Deputy、Trajectory Logger）
"""

import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

def orchestrate_execution(task_data: dict, dry_run: bool = False) -> dict:
    """编排执行流程"""
    
    task_id = task_data.get("task_id")
    workorders = task_data.get("workorders", [])
    
    execution_plan = {
        "task_id": task_id,
        "strategy": "long_task_queue",  # 复用长任务技能
        "steps": [],
        "checkpoints": [],
        "recovery_points": []
    }
    
    for wo in workorders:
        step = {
            "workorder_id": wo["id"],
            "goal": wo["goal"],
            "skill": wo["skill"],
            "model": wo.get("recommended_model", "auto"),
            "estimated_tokens": wo["estimated_tokens"],
            "estimated_cost": wo.get("estimated_cost", 0),
            "checkpoint_after": wo.get("checkpoint", False)
        }
        
        execution_plan["steps"].append(step)
        
        if wo.get("checkpoint"):
            execution_plan["checkpoints"].append(wo["id"])
            execution_plan["recovery_points"].append({
                "workorder_id": wo["id"],
                "resume_from": wo["id"]
            })
    
    # 生成长任务队列配置
    long_task_config = {
        "task_id": task_id,
        "mode": "queue_first",
        "subagent": True,
        "checkpoints": execution_plan["checkpoints"],
        "recovery": "checkpoint_based"
    }
    
    execution_plan["long_task_config"] = long_task_config
    execution_plan["created_at"] = datetime.now().isoformat()
    
    if dry_run:
        execution_plan["_dry_run"] = True
        execution_plan["_note"] = "这是预览，未实际执行"
    
    return execution_plan

def main():
    parser = argparse.ArgumentParser(description="Execution Orchestration: 执行编排")
    parser.add_argument("--input", required=True, help="输入任务 JSON 文件")
    parser.add_argument("--output", help="输出执行计划 JSON 文件")
    parser.add_argument("--dry-run", action="store_true", help="预览模式，不实际执行")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")
    
    args = parser.parse_args()
    
    # 读取输入
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"错误: 文件不存在 {args.input}", file=sys.stderr)
        return 1
    
    task_data = json.loads(input_path.read_text())
    
    # 编排
    execution_plan = orchestrate_execution(task_data, dry_run=args.dry_run)
    
    # 输出
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(json.dumps(execution_plan, ensure_ascii=False, indent=2))
        print(f"执行计划已生成: {args.output}")
        print(f"步骤数: {len(execution_plan['steps'])}")
        print(f"Checkpoint 数: {len(execution_plan['checkpoints'])}")
    elif args.json:
        print(json.dumps(execution_plan, ensure_ascii=False, indent=2))
    else:
        print(f"任务 ID: {execution_plan['task_id']}")
        print(f"策略: {execution_plan['strategy']}")
        print(f"步骤数: {len(execution_plan['steps'])}")
        print(f"Checkpoint 数: {len(execution_plan['checkpoints'])}")
        if args.dry_run:
            print("\n[预览模式] 未实际执行")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
