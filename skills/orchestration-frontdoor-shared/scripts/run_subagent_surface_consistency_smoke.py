#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLOSEOUT_RUNNER = ROOT / "scripts" / "subagent_closeout_runner.py"
HEARTBEAT_BRIDGE = ROOT / "scripts" / "subagent_heartbeat_bridge.py"
FIXTURE = ROOT / "fixtures" / "queue_closeout_base.md"
FIXTURE_TITLE = "@demo-agent: 桥接夹具（closeout smoke path）"


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return json.loads(proc.stdout)


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="subagent-surface-consistency-smoke-"))
    tasks_dir = temp_root / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    queue_path = tasks_dir / "QUEUE.md"
    queue_path.write_text(FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")

    launcher_state_path = tasks_dir / "subagent-launcher-state-surface-consistency-smoke.json"
    closeout_state_path = tasks_dir / "subagent-closeout-state-surface-consistency-smoke.json"
    registry_path = temp_root / ".openclaw" / "subagents" / "runs.json"
    registry_path.parent.mkdir(parents=True, exist_ok=True)

    child_session_id = "child-session-surface-consistency-smoke"
    child_session_key = "agent:demo-agent:subagent:surface-consistency-smoke"
    run_id = "run-surface-consistency-smoke"

    session_dir = temp_root / ".openclaw" / "agents" / "demo-agent" / "sessions"
    session_dir.mkdir(parents=True, exist_ok=True)
    session_log_path = session_dir / f"{child_session_id}.jsonl"
    session_log_path.write_text(
        json.dumps(
            {
                "type": "message",
                "id": "m1",
                "timestamp": "2026-03-23T00:50:00.000Z",
                "message": {
                    "role": "assistant",
                    "content": [{"type": "text", "text": "surface consistency smoke ok"}],
                },
            },
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    launcher_state_path.write_text(
        json.dumps(
            {
                "ok": True,
                "launcher_version": "subagent-handoff-runner-v1",
                "selected_title": FIXTURE_TITLE,
                "queue_path": str(queue_path),
                "agent_id": "demo-agent",
                "parent_session_key": "agent:demo-agent:main",
                "parent_session_id": "parent-session-surface-consistency-smoke",
                "child_session_key": child_session_key,
                "child_session_id": child_session_id,
                "runtime": "subagent",
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    registry_path.write_text(
        json.dumps(
            {
                "runs": {
                    run_id: {
                        "runId": run_id,
                        "childSessionKey": child_session_key,
                        "requesterSessionKey": "agent:demo-agent:main",
                        "task": "surface consistency smoke",
                        "cleanup": "keep",
                        "expectsCompletionMessage": True,
                        "spawnMode": "run",
                        "createdAt": 1774226900000,
                        "startedAt": 1774226900000,
                        "cleanupHandled": False,
                    }
                }
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    closeout_result = run_json(
        [
            "python3",
            str(CLOSEOUT_RUNNER),
            "--launcher-state",
            str(launcher_state_path),
            "--session-log",
            str(session_log_path),
            "--closeout-state",
            str(closeout_state_path),
            "--registry",
            str(registry_path),
            "--announce-mode",
            "mock",
            "--write",
        ],
        cwd=temp_root,
    )

    surface = closeout_result.get("surface_consistency") or {}
    if surface.get("authoritative_state") != "completed":
        raise RuntimeError(f"expected completed surface state: {json.dumps(closeout_result, ensure_ascii=False, indent=2)}")
    if surface.get("user_nudge_required") is not False:
        raise RuntimeError(f"expected no user nudge required: {json.dumps(closeout_result, ensure_ascii=False, indent=2)}")
    if surface.get("subagents_list", {}).get("source") != "openclaw-gateway-in-memory-subagentRuns":
        raise RuntimeError(f"unexpected subagents list source: {json.dumps(closeout_result, ensure_ascii=False, indent=2)}")
    message = (closeout_result.get("broadcast") or {}).get("message") or ""
    if "无需再催" not in message or "/subagents list" not in message:
        raise RuntimeError(f"expected surface note in closeout broadcast: {json.dumps(closeout_result, ensure_ascii=False, indent=2)}")

    heartbeat_result = run_json(
        [
            "python3",
            str(HEARTBEAT_BRIDGE),
            "--launcher-state",
            str(launcher_state_path),
            "--registry",
            str(registry_path),
            "--announce-mode",
            "mock",
            "--write",
        ],
        cwd=temp_root,
    )
    hb_surface = heartbeat_result.get("results", [{}])[0].get("surface_consistency") or {}
    if hb_surface.get("authoritative_state") != "completed":
        raise RuntimeError(f"expected heartbeat surface state to remain completed: {json.dumps(heartbeat_result, ensure_ascii=False, indent=2)}")

    print(
        json.dumps(
            {
                "ok": True,
                "surface_consistency": surface,
                "broadcast_message": message,
                "heartbeat_surface_consistency": hb_surface,
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
