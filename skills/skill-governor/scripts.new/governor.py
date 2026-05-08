#!/usr/bin/env python3
"""
Skill Governor - 系统入口层超级技能
主入口: 统一调度所有核心功能
"""

import sys
import json
import argparse
from pathlib import Path

CORE_DIR = Path(__file__).parent / "core"
UTILS_DIR = Path(__file__).parent / "utils"

def run_pipeline(task_description: str, dry_run: bool = False):
    """完整流程: Meta-Gate -> Decompose -> Optimize -> Orchestrate"""
    
    import subprocess
    
    print("=" * 60)
    print("Skill Governor - 完整流程")
    print("=" * 60)
    
    # Step 1: Meta-Gate
    print("\n[1/5] Meta-Gate: 任务接入判断...")
    result = subprocess.run([
        "python3", str(CORE_DIR / "meta_gate.py"),
        "--task", task_description,
        "--json"
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"错误: {result.stderr}")
        return 1
    
    meta_result = json.loads(result.stdout)
    print(f"  模式: {meta_result['mode']}")
    print(f"  预估步骤: {meta_result['estimated_steps']}")
    print(f"  预估 Token: {meta_result['estimated_tokens']}")
    print(f"  预估成本: ${meta_result['estimated_cost']}")
    print(f"  推荐模型: {meta_result['recommended_model']}")
    
    if meta_result['mode'] == 'direct':
        print("\n任务简单，建议直接执行，无需进入 Governor。")
        return 0
    
    # Step 2: Decompose
    print("\n[2/5] Decompose: 任务分解...")
    result = subprocess.run([
        "python3", str(CORE_DIR / "decompose_task.py"),
        "--task", task_description,
        "--steps", str(meta_result['estimated_steps']),
        "--json"
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"错误: {result.stderr}")
        return 1
    
    decompose_result = json.loads(result.stdout)
    print(f"  任务 ID: {decompose_result['task_id']}")
    print(f"  工单数量: {len(decompose_result['workorders'])}")
    print(f"  总预估 Token: {decompose_result['total_estimated_tokens']}")
    
    # Step 3: Optimize Cost
    print("\n[3/5] Optimize: 成本优化...")
    
    # 临时保存分解结果
    temp_file = Path("/tmp/governor_decompose.json")
    temp_file.write_text(json.dumps(decompose_result))
    
    result = subprocess.run([
        "python3", str(CORE_DIR / "optimize_cost.py"),
        "--input", str(temp_file),
        "--json"
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"错误: {result.stderr}")
        return 1
    
    optimize_result = json.loads(result.stdout)
    print(f"  优化前成本: ${optimize_result['total_cost_before']}")
    print(f"  优化后成本: ${optimize_result['total_cost_after']}")
    print(f"  节省: ${optimize_result['savings']} ({optimize_result['savings_ratio']*100:.1f}%)")
    
    # Step 4: Orchestrate
    print("\n[4/5] Orchestrate: 执行编排...")
    
    # 合并优化结果
    task_data = {
        **decompose_result,
        "workorders": optimize_result["workorders"]
    }
    
    temp_file.write_text(json.dumps(task_data))
    
    result = subprocess.run([
        "python3", str(CORE_DIR / "orchestrate_execution.py"),
        "--input", str(temp_file),
        "--dry-run" if dry_run else "",
        "--json"
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"错误: {result.stderr}")
        return 1
    
    orchestrate_result = json.loads(result.stdout)
    print(f"  策略: {orchestrate_result['strategy']}")
    print(f"  步骤数: {len(orchestrate_result['steps'])}")
    print(f"  Checkpoint 数: {len(orchestrate_result['checkpoints'])}")
    
    # Step 5: Summary
    print("\n[5/5] Summary: 执行摘要")
    print("=" * 60)
    print(f"任务 ID: {decompose_result['task_id']}")
    print(f"模式: {meta_result['mode']}")
    print(f"工单数: {len(decompose_result['workorders'])}")
    print(f"预估 Token: {meta_result['estimated_tokens']} -> {decompose_result['total_estimated_tokens']}")
    print(f"预估成本: ${meta_result['estimated_cost']} -> ${optimize_result['total_cost_after']}")
    print(f"成本节省: ${optimize_result['savings']} ({optimize_result['savings_ratio']*100:.1f}%)")
    print(f"压缩策略: {meta_result['compression_strategy']}")
    
    if dry_run:
        print("\n[预览模式] 未实际执行")
    else:
        print("\n[就绪] 可开始执行")
    
    print("=" * 60)
    
    return 0

def main():
    parser = argparse.ArgumentParser(description="Skill Governor - 系统入口层超级技能")
    parser.add_argument("--task", help="任务描述")
    parser.add_argument("--dry-run", action="store_true", help="预览模式")
    
    args = parser.parse_args()
    
    if not args.task:
        print("用法: python3 governor.py --task '任务描述' [--dry-run]")
        return 1
    
    return run_pipeline(args.task, args.dry_run)

if __name__ == "__main__":
    sys.exit(main())
