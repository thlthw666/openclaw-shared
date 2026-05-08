#!/usr/bin/env python3
import json
import tempfile
from pathlib import Path

from subagent_done_authority import build_done_authority


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="subagent-done-authority-smoke-"))
    queue_path = temp_root / "QUEUE.md"
    title = "@demo-agent: done authority smoke"
    queue_path.write_text(
        "# Task Queue\n\n## Ready\n\n## In Progress\n\n## Blocked\n\n## Done\n- [x] 2026-03-23：完成“done authority smoke”\n",
        encoding="utf-8",
    )

    launcher_state = {
        "selected_title": title,
        "queue_path": str(queue_path),
        "closeout": {
            "closed_out": True,
            "closed_out_at": "2026-03-23T09:00:00+08:00",
            "queue_transition": "In Progress -> Done",
            "child_result_final_message_timestamp": "2026-03-23T08:59:59+08:00",
        },
        "runtime_consistency": {
            "result": "reconciled",
            "effective_runtime_active": False,
            "matched_run": {"ended_at": 1774198799000},
        },
        "visible_broadcast": {
            "closeout": {
                "last_sent": False,
            }
        },
    }

    pending = build_done_authority(launcher_state)
    if pending.get("authoritative_state") != "closed_out_pending_surface":
        raise RuntimeError(json.dumps(pending, ensure_ascii=False, indent=2))

    launcher_state["visible_broadcast"]["closeout"]["last_sent"] = True
    completed = build_done_authority(launcher_state)
    if completed.get("authoritative_state") != "completed":
        raise RuntimeError(json.dumps(completed, ensure_ascii=False, indent=2))
    if completed.get("checks", {}).get("queue_done") is not True:
        raise RuntimeError(json.dumps(completed, ensure_ascii=False, indent=2))

    print(
        json.dumps(
            {
                "ok": True,
                "pending_state": pending.get("authoritative_state"),
                "completed_state": completed.get("authoritative_state"),
                "surface_note": completed.get("surface_note"),
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
