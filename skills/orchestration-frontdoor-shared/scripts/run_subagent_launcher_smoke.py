#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "subagent_handoff_runner.py"
FIXTURE = ROOT / "fixtures" / "queue_launcher_base.md"


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return json.loads(proc.stdout)


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="subagent-launcher-smoke-"))
    tasks_dir = temp_root / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    queue_path = tasks_dir / "QUEUE.md"
    queue_path.write_text(FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")

    session_state_path = temp_root / "SESSION-STATE.md"
    launcher_state_path = tasks_dir / "subagent-launcher-state.json"

    result = run_json(
        [
            "python3",
            str(RUNNER),
            "--queue",
            str(queue_path),
            "--title",
            "@demo-agent: 桥接夹具（launcher smoke path）",
            "--parent-session-key",
            "agent:demo-agent:main",
            "--launch",
            "--write",
            "--session-state",
            str(session_state_path),
            "--launcher-state",
            str(launcher_state_path),
            "--wait-seconds",
            "20",
        ],
        cwd=temp_root,
    )

    if not result.get("child_visible"):
        raise RuntimeError(f"child session was not observed: {json.dumps(result, ensure_ascii=False, indent=2)}")
    if (result.get("send_result") or {}).get("status") != "started":
        raise RuntimeError(f"chat.send did not start cleanly: {json.dumps(result, ensure_ascii=False, indent=2)}")
    if not session_state_path.exists():
        raise RuntimeError("SESSION-STATE.md was not written")
    if not launcher_state_path.exists():
        raise RuntimeError("launcher-state file was not written")

    updated_queue = queue_path.read_text(encoding="utf-8")
    in_progress_chunk = updated_queue.split("## In Progress", 1)[1].split("## Blocked", 1)[0]
    ready_chunk = updated_queue.split("## Ready", 1)[1].split("## In Progress", 1)[0]
    if "桥接夹具（launcher smoke path）" not in in_progress_chunk:
        raise RuntimeError("launcher smoke task was not moved into In Progress")
    if "桥接夹具（launcher smoke path）" in ready_chunk:
        raise RuntimeError("launcher smoke task still exists in Ready")

    print(
        json.dumps(
            {
                "ok": True,
                "launcher_version": result.get("launcher_version"),
                "send_status": (result.get("send_result") or {}).get("status"),
                "parent_session_key": result.get("parent_session_key"),
                "child_session_key": result.get("child_session_key"),
                "queue_transition": result.get("effects", {}).get("queue_transition"),
                "session_state_written": result.get("effects", {}).get("session_state_written"),
                "launcher_state_written": result.get("effects", {}).get("launcher_state_written"),
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
