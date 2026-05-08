#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRIDGE = ROOT / "scripts" / "queue_execution_bridge.py"
FIXTURE = ROOT / "fixtures" / "queue_bridge_base.md"


def run_json(cmd, cwd):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    data = json.loads(proc.stdout)
    return proc, data


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="queue-bridge-preflight-"))
    tasks_dir = temp_root / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    queue_path = tasks_dir / "QUEUE.md"
    queue_path.write_text(FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")

    session_state_path = temp_root / "SESSION-STATE.md"
    bridge_state_path = tasks_dir / "execution-bridge-state.json"

    heartbeat_cmd = [
        "python3",
        str(BRIDGE),
        "--queue",
        str(queue_path),
        "--title",
        "@demo-agent: 桥接夹具（heartbeat path）",
        "--start",
        "heartbeat",
        "--write",
        "--session-state",
        str(session_state_path),
        "--bridge-state",
        str(bridge_state_path),
    ]
    heartbeat_proc, heartbeat_data = run_json(heartbeat_cmd, cwd=temp_root)
    if heartbeat_proc.returncode != 0:
        raise RuntimeError(f"heartbeat preflight failed: {heartbeat_proc.stdout}\n{heartbeat_proc.stderr}")
    updated_queue = queue_path.read_text(encoding="utf-8")
    in_progress_chunk = updated_queue.split("## In Progress", 1)[1].split("## Blocked", 1)[0]
    if "@demo-agent: 桥接夹具（heartbeat path）" not in in_progress_chunk:
        raise RuntimeError("heartbeat task was not moved into In Progress")
    ready_chunk = updated_queue.split("## Ready", 1)[1].split("## In Progress", 1)[0]
    if "@demo-agent: 桥接夹具（heartbeat path）" in ready_chunk:
        raise RuntimeError("heartbeat task still exists in Ready")
    if not session_state_path.exists():
        raise RuntimeError("SESSION-STATE.md was not written")
    if not bridge_state_path.exists():
        raise RuntimeError("bridge state file was not written")

    subagent_cmd = [
        "python3",
        str(BRIDGE),
        "--queue",
        str(queue_path),
        "--title",
        "@demo-agent: 桥接夹具（subagent path）",
    ]
    subagent_proc, subagent_data = run_json(subagent_cmd, cwd=temp_root)
    if subagent_proc.returncode != 0:
        raise RuntimeError(f"subagent preflight failed: {subagent_proc.stdout}\n{subagent_proc.stderr}")
    if subagent_data.get("dispatch_kind") != "subagent_handoff":
        raise RuntimeError(f"expected subagent_handoff, got: {subagent_data.get('dispatch_kind')}")
    if not subagent_data.get("handoff_packet", {}).get("task_text"):
        raise RuntimeError("subagent handoff packet missing task_text")

    result = {
        "ok": True,
        "case_count": 2,
        "cases": [
            {
                "name": "heartbeat_start_current_session",
                "dispatch_kind": heartbeat_data["dispatch_kind"],
                "queue_transition": heartbeat_data["effects"]["queue_transition"],
                "session_state_written": heartbeat_data["effects"]["session_state_written"],
                "bridge_state_written": heartbeat_data["effects"]["bridge_state_written"],
            },
            {
                "name": "inspect_subagent_handoff",
                "dispatch_kind": subagent_data["dispatch_kind"],
                "reason": subagent_data["reason"],
                "task_text_preview": subagent_data["handoff_packet"]["task_text"].splitlines()[0],
            },
        ],
        "temp_root": str(temp_root),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
