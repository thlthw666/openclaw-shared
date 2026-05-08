#!/usr/bin/env python3
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from subagent_task_ledger import TASK_LEDGER_VERSION, refresh_task_ledger


def main() -> None:
    temp_root = Path(tempfile.mkdtemp(prefix="task-ledger-smoke-"))
    launcher_state_path = temp_root / "tasks" / "subagent-launcher-state-demo.json"
    launcher_state_path.parent.mkdir(parents=True, exist_ok=True)

    launcher_state = {
        "selected_title": "demo long task",
        "queue_path": str(temp_root / "tasks" / "QUEUE.md"),
        "runtime": "subagent",
        "agent_id": "demo-agent",
        "parent_session_key": "agent:demo-agent:main",
        "parent_session_id": "parent-session-id",
        "launch_requested": True,
        "launch_method": "chat.send",
        "send_result": {"runId": "run-demo", "status": "started"},
        "child_session_key": "agent:demo-agent:subagent:child-1",
        "child_session_id": "child-1",
        "child_visible": True,
        "effects": {"queue_transition": "Ready -> In Progress"},
        "progress": {
            "progress_state_path": str(temp_root / "tasks" / "subagent-progress-state-demo.json"),
            "updated_at": "2026-03-23T12:40:00+08:00",
            "current_milestone": "reply-contract-v2-implemented",
            "current_status": "in_progress",
            "current_note": "typed schema landed",
            "history_count": 1,
            "history": [
                {
                    "event_index": 1,
                    "milestone": "reply-contract-v2-implemented",
                    "status": "in_progress",
                    "note": "typed schema landed",
                    "updated_at": "2026-03-23T12:40:00+08:00",
                }
            ],
        },
        "closeout": {
            "closed_out": True,
            "closed_out_at": "2026-03-23T12:55:00+08:00",
            "queue_transition": "In Progress -> Done",
            "queue_done_line": "- [x] done",
            "closeout_state_path": str(temp_root / "tasks" / "subagent-closeout-state-demo.json"),
            "child_session_log": str(temp_root / "sessions" / "child-1.jsonl"),
            "child_result_final_message_id": "msg-final",
        },
        "runtime_consistency": {
            "result": "reconciled",
            "reason": "runtime registry reconciled from closeout state",
            "reconciled": True,
            "reconciled_at": "2026-03-23T12:56:00+08:00",
            "effective_runtime_active": False,
            "registry_path": str(temp_root / "subagents" / "runs.json"),
            "matched_run": {"run_id": "run-demo"},
        },
        "surface_consistency": {
            "authoritative_state": "completed",
            "stable_end_state": "closeout-visible + queue Done + runtime reconcile",
            "surface_note": "done is authoritative",
            "user_nudge_required": False,
            "updated_at": "2026-03-23T12:56:10+08:00",
            "summary": "closeout fully reconciled",
        },
        "visible_broadcast": {
            "progress": {
                "last_sent": True,
                "last_announced_event_index": 1,
                "last_reply_mode": "relay_to_latest_external",
                "last_signature": "progress:1",
                "last_attempted_at": "2026-03-23T12:41:00+08:00",
            },
            "closeout": {
                "last_sent": True,
                "last_reply_mode": "relay_to_latest_external",
                "last_announced_signature": "closeout:demo",
                "last_attempted_at": "2026-03-23T12:57:00+08:00",
            },
        },
    }

    ledger = refresh_task_ledger(launcher_state, launcher_state_path, write=True)
    ledger_path = Path((launcher_state.get("task_ledger") or {}).get("task_ledger_path") or "")

    if ledger.get("task_ledger_version") != TASK_LEDGER_VERSION:
        raise RuntimeError(f"unexpected task ledger version: {json.dumps(ledger, ensure_ascii=False, indent=2)}")
    if not ledger_path.exists():
        raise RuntimeError(f"task ledger file missing: {ledger_path}")
    if (ledger.get("current") or {}).get("lifecycle_state") != "completed":
        raise RuntimeError(f"expected completed lifecycle: {json.dumps(ledger, ensure_ascii=False, indent=2)}")
    if (ledger.get("signals") or {}).get("queue", {}).get("current_state") != "Done":
        raise RuntimeError(f"expected queue current_state=Done: {json.dumps(ledger, ensure_ascii=False, indent=2)}")
    if (ledger.get("signals") or {}).get("visible", {}).get("closeout_sent") is not True:
        raise RuntimeError(f"expected closeout_sent=true: {json.dumps(ledger, ensure_ascii=False, indent=2)}")
    timeline_types = [item.get("event_type") for item in ledger.get("timeline") or []]
    for required in ["launch", "progress", "closeout", "runtime_consistency", "surface_consistency", "visible_closeout"]:
        if required not in timeline_types:
            raise RuntimeError(f"missing {required} in task ledger timeline: {json.dumps(ledger, ensure_ascii=False, indent=2)}")

    print(
        json.dumps(
            {
                "ok": True,
                "task_ledger_version": ledger.get("task_ledger_version"),
                "task_ledger_path": str(ledger_path),
                "timeline_types": timeline_types,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
