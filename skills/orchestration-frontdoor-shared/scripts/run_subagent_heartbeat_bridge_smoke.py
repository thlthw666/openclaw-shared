#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "subagent_heartbeat_bridge.py"


def discover_agent_id() -> str:
    agents_dir = Path.home() / ".openclaw" / "agents"
    for path in sorted(agents_dir.glob("*-agent")):
        if path.is_dir():
            return path.name
    raise RuntimeError(f"no configured agent directories found under {agents_dir}")


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return json.loads(proc.stdout)


def build_queue(title_active: str, title_orphan: str):
    return f"""# Task Queue

## Ready

## In Progress

- [ ] {title_active}
  - Goal: active task should stay no-op under heartbeat bridge
  - Done: no-op verified
  - Reply: active ok
  - Runtime: subagent
  - Handoff: keep current child session untouched
  - Checkpoint: active child should block resume
  - Return-to-main: report active no-op

- [ ] {title_orphan}
  - Goal: orphaned task should be resumed by heartbeat bridge
  - Done: resume(mock) verified
  - Reply: orphan ok
  - Runtime: subagent
  - Handoff: orphan should resume through supervisor
  - Checkpoint: orphan should trigger resume
  - Return-to-main: report orphan resume

## Blocked

## Done
"""


def build_launcher(agent_id: str, title: str, queue_path: Path, progress_state_path: Path, child_session_key: str, child_session_id: str):
    return {
        "ok": True,
        "launcher_version": "subagent-handoff-runner-v1",
        "selected_title": title,
        "queue_path": str(queue_path),
        "agent_id": agent_id,
        "parent_session_key": f"agent:{agent_id}:main",
        "parent_session_id": "heartbeat-smoke-parent",
        "child_session_key": child_session_key,
        "child_session_id": child_session_id,
        "runtime": "subagent",
        "handoff_packet": {
            "title": title,
            "runtime": "subagent",
            "agent_id": agent_id,
            "goal": "heartbeat bridge smoke",
            "done": "heartbeat bridge smoke ok",
            "reply": "heartbeat bridge smoke ok",
            "checkpoint": "active => no-op / orphan => resume",
            "return_to_main": "report heartbeat bridge smoke",
            "task_text": "目标：\n- heartbeat bridge smoke\n",
        },
        "progress": {
            "progress_version": "subagent-progress-runner-v1",
            "progress_state_path": str(progress_state_path),
            "session_state_path": str(queue_path.parent.parent / "SESSION-STATE.md"),
            "runner_command_template": "python3 skills/orchestration-frontdoor/scripts/subagent_progress_runner.py --write",
            "updated_at": "2026-03-23T08:00:00+08:00",
            "current_milestone": "等待 heartbeat bridge",
            "current_status": "in_progress",
            "current_note": "heartbeat bridge smoke milestone",
            "history_count": 1,
            "latest_event": {
                "event_index": 1,
                "milestone": "等待 heartbeat bridge",
                "status": "in_progress",
                "note": "heartbeat bridge smoke milestone",
                "updated_at": "2026-03-23T08:00:00+08:00",
            },
            "history": [
                {
                    "event_index": 1,
                    "milestone": "等待 heartbeat bridge",
                    "status": "in_progress",
                    "note": "heartbeat bridge smoke milestone",
                    "updated_at": "2026-03-23T08:00:00+08:00",
                }
            ],
        },
        "closeout": {
            "launcher_state_path": str(queue_path.parent / f"subagent-launcher-state-{title}.json"),
            "closeout_state_path": str(queue_path.parent / f"subagent-closeout-state-{title}.json"),
            "session_state_path": str(queue_path.parent.parent / "SESSION-STATE.md"),
            "runner_command": "python3 skills/orchestration-frontdoor/scripts/subagent_closeout_runner.py --write",
        },
    }


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="heartbeat-bridge-smoke-"))
    tasks_dir = temp_root / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    queue_path = tasks_dir / "QUEUE.md"
    title_active = "@demo-agent: 桥接夹具（heartbeat active path）"
    title_orphan = "@demo-agent: 桥接夹具（heartbeat orphan path）"
    queue_path.write_text(build_queue(title_active, title_orphan), encoding="utf-8")

    registry_path = temp_root / ".openclaw" / "subagents" / "runs.json"
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    agent_id = discover_agent_id()

    registry_path.write_text(
        json.dumps(
            {
                "runs": {
                    "active-run": {
                        "runId": "active-run",
                        "requesterSessionKey": f"agent:{agent_id}:main",
                        "childSessionKey": f"agent:{agent_id}:subagent:heartbeat-active",
                        "startedAt": 10,
                        "endedAt": None,
                    },
                    "orphan-run": {
                        "runId": "orphan-run",
                        "requesterSessionKey": f"agent:{agent_id}:main",
                        "childSessionKey": f"agent:{agent_id}:subagent:heartbeat-orphan-old",
                        "startedAt": 20,
                        "endedAt": 30,
                    },
                }
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    active_launcher_path = tasks_dir / "subagent-launcher-state-heartbeat-active.json"
    active_progress_path = tasks_dir / "subagent-progress-state-heartbeat-active.json"
    orphan_launcher_path = tasks_dir / "subagent-launcher-state-heartbeat-orphan.json"
    orphan_progress_path = tasks_dir / "subagent-progress-state-heartbeat-orphan.json"

    active_launcher = build_launcher(
        agent_id,
        title_active,
        queue_path,
        active_progress_path,
        f"agent:{agent_id}:subagent:heartbeat-active",
        "heartbeat-active-id",
    )
    orphan_launcher = build_launcher(
        agent_id,
        title_orphan,
        queue_path,
        orphan_progress_path,
        f"agent:{agent_id}:subagent:heartbeat-orphan-old",
        "heartbeat-orphan-old-id",
    )

    active_launcher_path.write_text(json.dumps(active_launcher, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    active_progress_path.write_text(json.dumps({"progress": active_launcher["progress"]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    orphan_launcher_path.write_text(json.dumps(orphan_launcher, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    orphan_progress_path.write_text(json.dumps({"progress": orphan_launcher["progress"]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    result = run_json(
        [
            "python3",
            str(RUNNER),
            "--tasks-dir",
            str(tasks_dir),
            "--announce-mode",
            "mock",
            "--resume-mode",
            "mock",
            "--registry",
            str(registry_path),
            "--write",
        ],
        cwd=temp_root,
    )

    if result.get("counts", {}).get("progress_sent") != 2:
        raise RuntimeError(f"expected 2 progress broadcasts (latest pending updates), got: {json.dumps(result, ensure_ascii=False, indent=2)}")
    if result.get("counts", {}).get("active_noop") != 1:
        raise RuntimeError(f"expected 1 active no-op decision, got: {json.dumps(result, ensure_ascii=False, indent=2)}")
    if result.get("counts", {}).get("resumed") != 1:
        raise RuntimeError(f"expected 1 orphan resume decision, got: {json.dumps(result, ensure_ascii=False, indent=2)}")

    orphan_result = next(item for item in result.get("results", []) if item.get("selected_title") == title_orphan)
    if not (orphan_result.get("supervisor", {}).get("broadcast") or {}).get("sent"):
        raise RuntimeError(f"expected orphan resume to produce supervisor broadcast: {json.dumps(orphan_result, ensure_ascii=False, indent=2)}")

    active_result = next(item for item in result.get("results", []) if item.get("selected_title") == title_active)
    if (active_result.get("supervisor", {}).get("broadcast") or {}).get("sent"):
        raise RuntimeError("active task should not broadcast supervisor no-op")

    updated_orphan = json.loads(orphan_launcher_path.read_text(encoding="utf-8"))
    if (updated_orphan.get("visible_broadcast") or {}).get("progress", {}).get("last_announced_event_index") != 1:
        raise RuntimeError("orphan launcher-state should persist progress broadcast cursor")
    if (updated_orphan.get("supervisor") or {}).get("decision") != "resume":
        raise RuntimeError("orphan launcher-state should persist supervisor resume decision")

    print(
        json.dumps(
            {
                "ok": True,
                "heartbeat_bridge_version": result.get("heartbeat_bridge_version"),
                "counts": result.get("counts"),
                "tasks_dir": str(tasks_dir),
                "registry_path": str(registry_path),
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
