#!/usr/bin/env python3
import json
from pathlib import Path

from subagent_done_authority import build_done_authority

SURFACE_CONSISTENCY_VERSION = "subagent-surface-consistency-v1"


def build_surface_consistency(launcher_state: dict, *, runtime_consistency: dict | None = None, closeout_broadcast: dict | None = None):
    authority = build_done_authority(
        launcher_state,
        runtime_consistency=runtime_consistency,
        closeout_broadcast=closeout_broadcast,
    )
    runtime = authority.get("sources", {}).get("runtime", {})
    visible = authority.get("sources", {}).get("visible", {})
    subagents_list = authority.get("sources", {}).get("subagents_list", {})
    result = {
        "ok": True,
        "surface_consistency_version": SURFACE_CONSISTENCY_VERSION,
        "updated_at": authority.get("updated_at"),
        "authoritative_state": authority.get("authoritative_state"),
        "stable_end_state": authority.get("stable_end_state"),
        "summary": authority.get("summary"),
        "surface_note": authority.get("surface_note"),
        "user_nudge_required": authority.get("user_nudge_required"),
        "closeout_closed_out": authority.get("checks", {}).get("closeout_closed_out"),
        "queue_done": authority.get("checks", {}).get("queue_done"),
        "runtime_reconciled": authority.get("checks", {}).get("runtime_reconciled"),
        "runtime_effective_inactive": authority.get("checks", {}).get("runtime_done"),
        "visible_closeout_sent": visible.get("sent"),
        "visible_closeout_pending_replay": visible.get("pending_replay"),
        "subagents_list": subagents_list,
        "runtime_registry": {
            "path": runtime.get("path"),
            "result": runtime.get("result"),
            "effective_runtime_active": not bool(runtime.get("inactive")),
            "matched_run": runtime.get("matched_run"),
        },
        "done_authority": authority,
    }

    launcher_state["surface_consistency"] = result
    closeout = launcher_state.get("closeout") or {}
    closeout["surface_note"] = result["surface_note"]
    closeout["stable_end_state"] = result["stable_end_state"]
    closeout["authoritative_surface_state"] = result["authoritative_state"]
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--launcher-state", required=True)
    args = parser.parse_args()
    path = Path(args.launcher_state).resolve()
    payload = json.loads(path.read_text(encoding="utf-8"))
    result = build_surface_consistency(payload)
    print(json.dumps(result, ensure_ascii=False, indent=2))
