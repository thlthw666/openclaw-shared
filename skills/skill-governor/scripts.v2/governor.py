#!/usr/bin/env python3
"""
Skill Governor - 超级管理技能主入口

定位: 超级管理技能（全生命周期 + 运行时治理 + 质量保证 + 系统集成 + 进化学习）
"""

import sys
import json
import argparse
from pathlib import Path
import subprocess

# 模块路径
SCRIPT_DIR = Path(__file__).parent
CORE = SCRIPT_DIR / "core"
LIFECYCLE = SCRIPT_DIR / "lifecycle"
RUNTIME = SCRIPT_DIR / "runtime"
QUALITY = SCRIPT_DIR / "quality"
INTEGRATION = SCRIPT_DIR / "integration"
EVOLUTION = SCRIPT_DIR / "evolution"
VISUALIZATION = SCRIPT_DIR / "visualization"
UTILS = SCRIPT_DIR / "utils"

def run_module(module_path: Path, args: list) -> dict:
    """运行模块脚本"""
    try:
        result = subprocess.run(
            ["python3", str(module_path)] + args,
            capture_output=True,
            text=True,
            check=True
        )
        return {"success": True, "output": result.stdout, "error": ""}
    except subprocess.CalledProcessError as e:
        return {"success": False, "output": e.stdout, "error": e.stderr}

def main():
    parser = argparse.ArgumentParser(
        description="Skill Governor - 超级管理技能",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
模块说明:
  core        - 核心功能（任务接入、分解、编排、压缩、优化、状态管理）
  lifecycle   - 任务生命周期（路由、收尾、反思、自动推进）
  runtime     - 运行时治理（监控、优化、诊断）
  quality     - 质量保证（测试、规则管理）
  integration - 系统集成（多系统同步、工具集成）
  evolution   - 进化学习（模式识别、知识写回）
  visualization - 可视化监控（仪表盘、三维指标）

使用示例:
  # 完整流程
  python3 governor.py --task "复杂任务描述" --mode full
  
  # 只运行核心功能
  python3 governor.py --task "简单任务" --mode core
  
  # 预览模式
  python3 governor.py --task "任务" --dry-run
  
  # 直接调用模块
  python3 core/meta_gate.py --task "任务" --json
        """
    )
    
    parser.add_argument("--task", help="任务描述")
    parser.add_argument("--mode", 
                       choices=["full", "core", "runtime", "quality", "integration", "evolution", "visualization"],
                       default="full",
                       help="运行模式")
    parser.add_argument("--dry-run", action="store_true", help="预览模式（不实际执行）")
    parser.add_argument("--json", action="store_true", help="JSON 输出")
    parser.add_argument("--module", help="直接调用指定模块（如 core/meta_gate.py）")
    parser.add_argument("--module-args", nargs="*", default=[], help="传递给模块的参数")
    
    args = parser.parse_args()
    
    # 直接调用模块
    if args.module:
        module_path = SCRIPT_DIR / args.module
        if not module_path.exists():
            print(f"错误: 模块不存在: {module_path}", file=sys.stderr)
            return 1
        
        result = run_module(module_path, args.module_args)
        print(result["output"])
        if not result["success"]:
            print(result["error"], file=sys.stderr)
            return 1
        return 0
    
    # 完整流程
    if not args.task:
        parser.print_help()
        return 1
    
    if not args.json:
        print("=" * 80)
        print("Skill Governor - 超级管理技能")
        print("=" * 80)
        print(f"任务: {args.task}")
        print(f"模式: {args.mode}")
        print(f"预览: {args.dry_run}")
        print("=" * 80)
    
    # 执行流程
    workflow = {
        "task": args.task,
        "mode": args.mode,
        "dry_run": args.dry_run,
        "steps": []
    }
    
    # 1. Meta-Gate 判断
    if not args.json:
        print("\n[1/6] Meta-Gate 判断...")
    
    gate_result = run_module(
        CORE / "meta_gate.py",
        ["--task", args.task, "--json"]
    )
    
    if gate_result["success"]:
        gate_data = json.loads(gate_result["output"])
        workflow["steps"].append({"name": "meta_gate", "result": gate_data})
        
        if not args.json:
            print(f"  - 模式: {gate_data.get('mode', 'unknown')}")
            print(f"  - 预估步骤: {gate_data.get('estimated_steps', 0)}")
            print(f"  - 预估 Token: {gate_data.get('estimated_tokens', 0)}")
            print(f"  - 预估成本: ${gate_data.get('estimated_cost', 0)}")
    
    # 2. 任务分解
    if args.mode in ["full", "core"]:
        if not args.json:
            print("\n[2/6] 任务分解...")
        
        decompose_result = run_module(
            CORE / "decompose_task.py",
            ["--task", args.task, "--steps", "4", "--json"]
        )
        
        if decompose_result["success"]:
            decompose_data = json.loads(decompose_result["output"])
            workflow["steps"].append({"name": "decompose", "result": decompose_data})
            
            if not args.json:
                print(f"  - 工单数: {len(decompose_data.get('workorders', []))}")
                print(f"  - 总 Token: {decompose_data.get('total_estimated_tokens', 0)}")
    
    # 3. 成本优化
    if args.mode in ["full", "core"]:
        if not args.json:
            print("\n[3/6] 成本优化...")
        print("  - 跳过（需要工单数据）")
    
    # 4. 执行编排
    if args.mode in ["full", "core"]:
        if not args.json:
            print("\n[4/6] 执行编排...")
        print("  - 跳过（需要优化后的工单）")
    
    # 5. 运行时监控
    if args.mode in ["full", "runtime"]:
        if not args.json:
            print("\n[5/6] 运行时监控...")
        print("  - 跳过（需要实际执行）")
    
    # 6. 质量保证
    if args.mode in ["full", "quality"]:
        if not args.json:
            print("\n[6/6] 质量保证...")
        print("  - 跳过（需要执行结果）")
    
    # 输出结果
    if args.json:
        print(json.dumps(workflow, indent=2, ensure_ascii=False))
    else:
        print("\n" + "=" * 80)
        print("流程完成")
        print("=" * 80)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
