#!/usr/bin/env python3
"""
State Management: 状态管理
职责: 记录执行进度、支持失败恢复（复用 Trajectory Logger）
"""

import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

# 复用 Trajectory Logger
TRAJECTORY_LOGGER = Path("/root/.openclaw/shared-python/trajectory_logger.py")

def record_workorder_state(workorder_id: str, status: str, result: dict = None, error: str = None) -> dict:
    """记录工单状态"""
    
    state = {
        "workorder_id": workorder_id,
        "status": status,  # pending/running/completed/failed
        "timestamp": datetime.now().isoformat(),
        "result": result or {},
        "error": error
    }
    
    # 写入状态文件
    state_dir = Path("/root/.openclaw/workspace-tech-explorer-agent/skills/skill-governor/data/states")
    state_dir.mkdir(parents=True, exist_ok=True)
    
    state_file = state_dir / f"{workorder_id}.json"
    state_file.write_text(json.dumps(state, ensure_ascii=False, indent=2))
    
    # 同时记录到 Trajectory Logger（如果可用）
    if TRAJECTORY_LOGGER.exists():
        try:
            import subprocess
            subprocess.run([
                "python3", str(TRAJECTORY_LOGGER),
                "workorder",
                json.dumps({"workorder_id": workorder_id, "status": status}),
                f"工单 {workorder_id} 状态: {status}",
                "--success" if status == "completed" else "--agent", "skill-governor"
            ], check=False, capture_output=True)
        except Exception:
            pass  # 静默失败，不影响主流程
    
    return state

def get_workorder_state(workorder_id: str) -> dict:
    """获取工单状态"""
    
    state_file = Path(f"/root/.openclaw/workspace-tech-explorer-agent/skills/skill-governor/data/states/{workorder_id}.json")
    
    if not state_file.exists():
        return {"status": "not_found"}
    
    return json.loads(state_file.read_text())

def find_last_checkpoint(task_id: str) -> dict:
    """查找最近的 checkpoint"""
    
    state_dir = Path("/root/.openclaw/workspace-tech-explorer-agent/skills/skill-governor/data/states")
    
    if not state_dir.exists():
        return None
    
    checkpoints = []
    for state_file in state_dir.glob(f"{task_id}_*.json"):
        state = json.loads(state_file.read_text())
        if state.get("status") == "completed" and state.get("checkpoint"):
            checkpoints.append(state)
    
    if not checkpoints:
        return None
    
    # 返回最新的 checkpoint
    checkpoints.sort(key=lambda x: x["timestamp"], reverse=True)
    return checkpoints[0]

def main():
    parser = argparse.ArgumentParser(description="State Management: 状态管理")
    parser.add_argument("--action", required=True, choices=["record", "get", "checkpoint"], help="操作类型")
    parser.add_argument("--workorder-id", help="工单 ID")
    parser.add_argument("--task-id", help="任务 ID（用于查找 checkpoint）")
    parser.add_argument("--status", help="状态（pending/running/completed/failed）")
    parser.add_argument("--result", help="结果 JSON")
    parser.add_argument("--error", help="错误信息")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")
    
    args = parser.parse_args()
    
    if args.action == "record":
        if not args.workorder_id or not args.status:
            print("错误: record 需要 --workorder-id 和 --status", file=sys.stderr)
            return 1
        
        result = json.loads(args.result) if args.result else None
        state = record_workorder_state(args.workorder_id, args.status, result, args.error)
        
        if args.json:
            print(json.dumps(state, ensure_ascii=False, indent=2))
        else:
            print(f"已记录: {args.workorder_id} -> {args.status}")
    
    elif args.action == "get":
        if not args.workorder_id:
            print("错误: get 需要 --workorder-id", file=sys.stderr)
            return 1
        
        state = get_workorder_state(args.workorder_id)
        
        if args.json:
            print(json.dumps(state, ensure_ascii=False, indent=2))
        else:
            print(f"状态: {state.get('status', 'unknown')}")
    
    elif args.action == "checkpoint":
        if not args.task_id:
            print("错误: checkpoint 需要 --task-id", file=sys.stderr)
            return 1
        
        checkpoint = find_last_checkpoint(args.task_id)
        
        if checkpoint:
            if args.json:
                print(json.dumps(checkpoint, ensure_ascii=False, indent=2))
            else:
                print(f"最近 checkpoint: {checkpoint['workorder_id']} @ {checkpoint['timestamp']}")
        else:
            print("未找到 checkpoint")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
