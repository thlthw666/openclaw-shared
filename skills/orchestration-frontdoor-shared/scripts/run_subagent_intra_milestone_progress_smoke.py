#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "subagent_heartbeat_bridge.py"


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return json.loads(proc.stdout)


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="intra-milestone-progress-smoke-"))
    tasks_dir = temp_root / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    queue_path = tasks_dir / "QUEUE.md"
    title = "@demo-agent: 桥接夹具（intra milestone progress smoke）"
    queue_path.write_text(
        """# Task Queue

## Ready

## In Progress

- [ ] @demo-agent: 桥接夹具（intra milestone progress smoke）
  - Goal: same milestone heartbeat replay should avoid long silence
  - Done: heartbeat bridge replays one stale progress broadcast without mutating history
  - Reply: same milestone replay ok
  - Runtime: subagent
  - Handoff: keep current child session active
  - Checkpoint: stale replay once, immediate second heartbeat no-op
  - Return-to-main: report same milestone replay smoke

## Blocked

## Done
""",
        encoding="utf-8",
    )

    registry_path = temp_root / ".openclaw" / "subagents" / "runs.json"
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    registry_path.write_text(
        json.dumps(
            {
                "runs": {
                    "active-run": {
                        "runId": "active-run",
                        "requesterSessionKey": "agent:demo-agent:main",
                        "childSessionKey": "agent:demo-agent:subagent:intra-progress",
                        "startedAt": 10,
                        "endedAt": None,
                    }
                }
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    launcher_state_path = tasks_dir / "subagent-launcher-state-intra-progress.json"
    progress_state_path = tasks_dir / "subagent-progress-state-intra-progress.json"
    session_state_path = temp_root / "SESSION-STATE.md"

    launcher_state = {
        "ok": True,
        "launcher_version": "subagent-handoff-runner-v1",
        "selected_title": title,
        "queue_path": str(queue_path),
        "agent_id": "demo-agent",
        "parent_session_key": "agent:demo-agent:main",
        "parent_session_id": "demo-parent",
        "child_session_key": "agent:demo-agent:subagent:intra-progress",
        "child_session_id": "demo-child",
        "runtime": "subagent",
        "handoff_packet": {
            "title": title,
            "runtime": "subagent",
            "agent_id": "demo-agent",
            "goal": "intra milestone progress smoke",
            "done": "heartbeat replay emits one same-milestone update and keeps history stable",
            "reply": "same milestone replay ok",
            "checkpoint": "stale replay once, cooldown after immediate rerun",
            "return_to_main": "report same milestone replay smoke",
            "task_text": "目标：\n- intra milestone progress smoke\n",
        },
        "progress": {
            "progress_version": "subagent-progress-runner-v1",
            "progress_state_path": str(progress_state_path),
            "session_state_path": str(session_state_path),
            "runner_command_template": "python3 skills/orchestration-frontdoor/scripts/subagent_progress_runner.py --write",
            "updated_at": "2026-03-23T08:00:00+08:00",
            "current_milestone": "阶段一：同里程碑持续推进",
            "current_status": "in_progress",
            "current_note": "正在持续推进同一里程碑，等待 heartbeat bridge 补播报",
            "history_count": 1,
            "latest_event": {
                "event_index": 1,
                "milestone": "阶段一：同里程碑持续推进",
                "status": "in_progress",
                "note": "正在持续推进同一里程碑，等待 heartbeat bridge 补播报",
                "updated_at": "2026-03-23T08:00:00+08:00",
            },
            "history": [
                {
                    "event_index": 1,
                    "milestone": "阶段一：同里程碑持续推进",
                    "status": "in_progress",
                    "note": "正在持续推进同一里程碑，等待 heartbeat bridge 补播报",
                    "updated_at": "2026-03-23T08:00:00+08:00",
                }
            ],
            "intra_milestone_broadcast": {
                "policy_version": "subagent-intra-milestone-progress-v1",
                "enabled": True,
                "replay_via": "heartbeat_bridge",
                "stale_after_seconds": 60,
                "allowed_statuses": ["in_progress"],
                "history_mutation": "none",
            },
        },
        "visible_broadcast": {
            "broadcast_version": "subagent-visible-broadcast-v2",
            "progress": {
                "last_announced_event_index": 1,
                "last_announced_at": "2026-03-23T08:10:00+08:00",
                "last_pending_count": 1,
                "last_reply_mode": "reply_to_current",
                "last_signature": "progress:1:2026-03-23T08:00:00+08:00",
                "last_attempted_at": "2026-03-23T08:10:00+08:00",
                "last_mode": "mock",
                "last_message": "old milestone broadcast",
                "last_sent": True,
            }
        },
    }

    launcher_state_path.write_text(json.dumps(launcher_state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    progress_state_path.write_text(json.dumps({"progress": launcher_state["progress"]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    session_state_path.write_text("# SESSION-STATE.md\n", encoding="utf-8")

    first = run_json(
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

    if first.get("counts", {}).get("progress_sent") != 1:
        raise RuntimeError(f"expected one same-milestone replay broadcast: {json.dumps(first, ensure_ascii=False, indent=2)}")

    first_result = first.get("results", [])[0]
    if not (first_result.get("progress_broadcast") or {}).get("replayed"):
        raise RuntimeError(f"expected replay flag on stale heartbeat broadcast: {json.dumps(first_result, ensure_ascii=False, indent=2)}")

    updated_launcher = json.loads(launcher_state_path.read_text(encoding="utf-8"))
    if updated_launcher.get("progress", {}).get("history_count") != 1:
        raise RuntimeError("same-milestone replay must not mutate progress history")
    if (updated_launcher.get("visible_broadcast") or {}).get("progress", {}).get("last_replay_mode") != "heartbeat_stale":
        raise RuntimeError(f"expected visible progress replay metadata: {json.dumps(updated_launcher, ensure_ascii=False, indent=2)}")

    second = run_json(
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
    if second.get("counts", {}).get("progress_sent") != 0:
        raise RuntimeError(f"immediate second heartbeat should respect replay cooldown: {json.dumps(second, ensure_ascii=False, indent=2)}")

    second_result = second.get("results", [])[0]
    if (second_result.get("progress_broadcast") or {}).get("sent"):
        raise RuntimeError("second heartbeat unexpectedly rebroadcast same milestone")

    print(
        json.dumps(
            {
                "ok": True,
                "heartbeat_bridge_version": first.get("heartbeat_bridge_version"),
                "replayed": True,
                "cooldown_respected": True,
                "progress_history_count": updated_launcher.get("progress", {}).get("history_count"),
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
