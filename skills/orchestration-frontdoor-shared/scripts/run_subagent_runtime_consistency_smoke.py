#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLOSEOUT_RUNNER = ROOT / "scripts" / "subagent_closeout_runner.py"
HEARTBEAT_RUNNER = ROOT / "scripts" / "subagent_heartbeat_bridge.py"
FIXTURE = ROOT / "fixtures" / "queue_closeout_base.md"


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return json.loads(proc.stdout)


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="subagent-runtime-consistency-smoke-"))
    tasks_dir = temp_root / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    queue_path = tasks_dir / "QUEUE.md"
    queue_path.write_text(FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")

    launcher_state_path = tasks_dir / "subagent-launcher-state-runtime-consistency-smoke.json"
    closeout_state_path = tasks_dir / "subagent-closeout-state-runtime-consistency-smoke.json"
    registry_path = temp_root / ".openclaw" / "subagents" / "runs.json"
    registry_path.parent.mkdir(parents=True, exist_ok=True)

    child_session_id = "child-session-runtime-consistency-smoke"
    child_session_key = "agent:demo-agent:subagent:runtime-consistency-smoke"
    run_id = "run-runtime-consistency-smoke"

    session_dir = temp_root / ".openclaw" / "agents" / "demo-agent" / "sessions"
    session_dir.mkdir(parents=True, exist_ok=True)
    session_log_path = session_dir / f"{child_session_id}.jsonl"
    session_log_path.write_text(
        "\n".join(
            [
                json.dumps(
                    {
                        "type": "message",
                        "id": "m1",
                        "timestamp": "2026-03-23T08:23:40.000+08:00",
                        "message": {
                            "role": "assistant",
                            "content": [{"type": "text", "text": "runtime consistency smoke ok"}],
                        },
                    },
                    ensure_ascii=False,
                )
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    launcher_state_path.write_text(
        json.dumps(
            {
                "ok": True,
                "launcher_version": "subagent-handoff-runner-v1",
                "selected_title": "@demo-agent: 桥接夹具（closeout smoke path）",
                "queue_path": str(queue_path),
                "agent_id": "demo-agent",
                "parent_session_key": "agent:demo-agent:main",
                "parent_session_id": "parent-session-runtime-consistency-smoke",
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
                        "task": "runtime consistency smoke",
                        "cleanup": "keep",
                        "expectsCompletionMessage": True,
                        "spawnMode": "run",
                        "createdAt": 1774225000000,
                        "startedAt": 1774225000000,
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

    if closeout_result.get("runtime_consistency", {}).get("result") != "reconciled":
        raise RuntimeError(f"expected runtime reconciliation: {json.dumps(closeout_result, ensure_ascii=False, indent=2)}")
    if not closeout_result.get("writes", {}).get("runtime_registry_updated"):
        raise RuntimeError(f"expected runtime registry write: {json.dumps(closeout_result, ensure_ascii=False, indent=2)}")

    registry_payload = json.loads(registry_path.read_text(encoding="utf-8"))
    run_entry = registry_payload["runs"][run_id]
    if run_entry.get("endedAt") is None:
        raise RuntimeError(f"expected endedAt in registry: {json.dumps(run_entry, ensure_ascii=False, indent=2)}")
    if run_entry.get("cleanupCompletedAt") is None:
        raise RuntimeError(f"expected cleanupCompletedAt in registry: {json.dumps(run_entry, ensure_ascii=False, indent=2)}")
    if run_entry.get("outcome") != {"status": "ok"}:
        raise RuntimeError(f"expected ok outcome in registry: {json.dumps(run_entry, ensure_ascii=False, indent=2)}")
    if run_entry.get("endedReason") != "subagent-complete":
        raise RuntimeError(f"expected subagent-complete reason: {json.dumps(run_entry, ensure_ascii=False, indent=2)}")

    heartbeat_result = run_json(
        [
            "python3",
            str(HEARTBEAT_RUNNER),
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
    hb_runtime = heartbeat_result.get("results", [{}])[0].get("runtime_consistency", {})
    if hb_runtime.get("result") != "already-finished":
        raise RuntimeError(f"expected heartbeat replay to see already-finished runtime: {json.dumps(heartbeat_result, ensure_ascii=False, indent=2)}")

    print(
        json.dumps(
            {
                "ok": True,
                "queue_transition": closeout_result.get("queue", {}).get("queue_transition"),
                "runtime_consistency": closeout_result.get("runtime_consistency"),
                "heartbeat_runtime_consistency": hb_runtime,
                "launcher_state_path": str(launcher_state_path),
                "registry_path": str(registry_path),
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
