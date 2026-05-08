#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

TASK_LEDGER_VERSION = "task-ledger-v2"


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: dict[str, Any]):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def resolve_task_ledger_path(launcher_state_path: Path, explicit: str | None = None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    stem = launcher_state_path.stem.replace("launcher-state", "task-ledger")
    if stem == launcher_state_path.stem:
        stem = f"{launcher_state_path.stem}-ledger"
    return launcher_state_path.with_name(f"{stem}.json")


def normalize_path(value: Any) -> str | None:
    if not value:
        return None
    try:
        return str(Path(str(value)).expanduser().resolve())
    except Exception:
        return str(value)


def truthy(value) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"true", "1", "yes", "y"}


def infer_queue_state(launcher_state: dict[str, Any]) -> str:
    closeout = launcher_state.get("closeout") or {}
    if closeout.get("closed_out"):
        return "Done"
    transition = ((launcher_state.get("effects") or {}).get("queue_transition") or "").strip()
    if transition.endswith("-> In Progress"):
        return "In Progress"
    if transition.endswith("-> Ready"):
        return "Ready"
    if transition.endswith("-> Done"):
        return "Done"
    progress = launcher_state.get("progress") or {}
    if progress.get("history_count"):
        return "In Progress"
    if launcher_state.get("launch_requested"):
        return "Launched"
    return "Queued"


def earliest(*values: Any) -> str | None:
    for value in values:
        if value:
            return str(value)
    return None


def build_identity(launcher_state: dict[str, Any], launcher_state_path: Path, task_ledger_path: Path) -> dict[str, Any]:
    packet = launcher_state.get("handoff_packet") or {}
    send_result = launcher_state.get("send_result") or {}
    return {
        "title": launcher_state.get("selected_title") or packet.get("title"),
        "agent_id": launcher_state.get("agent_id") or packet.get("agent_id"),
        "runtime": launcher_state.get("runtime") or packet.get("runtime"),
        "launcher_state_path": str(launcher_state_path),
        "task_ledger_path": str(task_ledger_path),
        "queue_path": normalize_path(launcher_state.get("queue_path")),
        "parent_session_key": launcher_state.get("parent_session_key") or packet.get("parent_session_key_hint"),
        "parent_session_id": launcher_state.get("parent_session_id"),
        "child_session_key": launcher_state.get("child_session_key"),
        "child_session_id": launcher_state.get("child_session_id"),
        "child_visible": bool(launcher_state.get("child_visible")),
        "run_id": send_result.get("runId"),
    }


def build_sources(launcher_state: dict[str, Any], launcher_state_path: Path, task_ledger_path: Path) -> dict[str, Any]:
    progress = launcher_state.get("progress") or {}
    closeout = launcher_state.get("closeout") or {}
    runtime = launcher_state.get("runtime_consistency") or {}
    visible = launcher_state.get("visible_broadcast") or {}
    surface = launcher_state.get("surface_consistency") or {}
    return {
        "launcher_state": str(launcher_state_path),
        "task_ledger": str(task_ledger_path),
        "queue": normalize_path(launcher_state.get("queue_path")),
        "progress_state": normalize_path(progress.get("progress_state_path")),
        "closeout_state": normalize_path(closeout.get("closeout_state_path")),
        "session_state": normalize_path(progress.get("session_state_path") or closeout.get("session_state_path")),
        "runtime_registry": normalize_path(runtime.get("registry_path") or (runtime.get("runtime_registry") or {}).get("path")),
        "child_session_log": normalize_path(closeout.get("child_session_log")),
        "visible_progress_signature": ((visible.get("progress") or {}).get("last_signature")),
        "visible_closeout_signature": ((visible.get("closeout") or {}).get("last_signature")),
        "surface_authority": surface.get("authoritative_state"),
    }


def build_launch_event(launcher_state: dict[str, Any]) -> dict[str, Any] | None:
    if not launcher_state.get("launch_requested") and not launcher_state.get("child_session_key"):
        return None
    effects = launcher_state.get("effects") or {}
    progress = launcher_state.get("progress") or {}
    closeout = launcher_state.get("closeout") or {}
    send_result = launcher_state.get("send_result") or {}
    return {
        "event_type": "launch",
        "occurred_at": earliest((progress.get("history") or [{}])[0].get("updated_at") if (progress.get("history") or []) else None, closeout.get("closed_out_at")),
        "signal": "launcher_state",
        "summary": "subagent launcher dispatched and queue moved into active execution",
        "payload": {
            "launch_requested": bool(launcher_state.get("launch_requested")),
            "launch_method": launcher_state.get("launch_method"),
            "queue_transition": effects.get("queue_transition"),
            "child_session_key": launcher_state.get("child_session_key"),
            "child_session_id": launcher_state.get("child_session_id"),
            "child_visible": bool(launcher_state.get("child_visible")),
            "run_id": send_result.get("runId"),
            "send_status": send_result.get("status"),
        },
    }


def build_progress_events(launcher_state: dict[str, Any]) -> list[dict[str, Any]]:
    progress = launcher_state.get("progress") or {}
    events = []
    for item in progress.get("history") or []:
        events.append({
            "event_type": "progress",
            "occurred_at": item.get("updated_at"),
            "signal": "progress",
            "summary": f"milestone={item.get('milestone') or 'unknown'} status={item.get('status') or 'unknown'}",
            "payload": {
                "event_index": item.get("event_index"),
                "milestone": item.get("milestone"),
                "status": item.get("status"),
                "note": item.get("note"),
            },
        })
    return events


def build_visible_events(launcher_state: dict[str, Any]) -> list[dict[str, Any]]:
    visible = launcher_state.get("visible_broadcast") or {}
    events = []
    progress = visible.get("progress") or {}
    if progress.get("last_attempted_at"):
        events.append({
            "event_type": "visible_progress",
            "occurred_at": progress.get("last_attempted_at") or progress.get("last_announced_at"),
            "signal": "visible.progress",
            "summary": "progress milestone pushed to parent session / last-mile layer",
            "payload": {
                "sent": bool(progress.get("last_sent")),
                "reply_mode": progress.get("last_reply_mode"),
                "event_index": progress.get("last_announced_event_index"),
                "signature": progress.get("last_signature"),
                "replay_mode": progress.get("last_replay_mode"),
                "replay_reason": progress.get("last_replay_reason"),
                "replay_elapsed_seconds": progress.get("last_replay_elapsed_seconds"),
            },
        })
    closeout = visible.get("closeout") or {}
    if closeout.get("last_attempted_at"):
        events.append({
            "event_type": "visible_closeout",
            "occurred_at": closeout.get("last_attempted_at") or closeout.get("last_announced_at"),
            "signal": "visible.closeout",
            "summary": "final closeout pushed to parent session / last-mile layer",
            "payload": {
                "sent": bool(closeout.get("last_sent")),
                "reply_mode": closeout.get("last_reply_mode"),
                "signature": closeout.get("last_announced_signature") or closeout.get("last_signature"),
            },
        })
    return events


def build_closeout_events(launcher_state: dict[str, Any]) -> list[dict[str, Any]]:
    closeout = launcher_state.get("closeout") or {}
    runtime = launcher_state.get("runtime_consistency") or {}
    surface = launcher_state.get("surface_consistency") or {}
    events = []
    if closeout.get("closed_out"):
        events.append({
            "event_type": "closeout",
            "occurred_at": closeout.get("closed_out_at"),
            "signal": "closeout",
            "summary": f"queue_transition={closeout.get('queue_transition') or 'unknown'}",
            "payload": {
                "closed_out": True,
                "queue_transition": closeout.get("queue_transition"),
                "queue_done_line": closeout.get("queue_done_line"),
                "doc_url": closeout.get("doc_url"),
                "child_result_final_message_id": closeout.get("child_result_final_message_id"),
            },
        })
    if runtime.get("result") and runtime.get("result") != "skipped":
        events.append({
            "event_type": "runtime_consistency",
            "occurred_at": runtime.get("reconciled_at") or closeout.get("closed_out_at"),
            "signal": "runtime_consistency",
            "summary": runtime.get("reason") or runtime.get("result"),
            "payload": {
                "result": runtime.get("result"),
                "reconciled": runtime.get("reconciled"),
                "effective_runtime_active": runtime.get("effective_runtime_active"),
                "matched_run": runtime.get("matched_run"),
            },
        })
    if surface.get("authoritative_state"):
        events.append({
            "event_type": "surface_consistency",
            "occurred_at": surface.get("updated_at") or closeout.get("closed_out_at"),
            "signal": "surface_consistency",
            "summary": surface.get("summary") or surface.get("authoritative_state"),
            "payload": {
                "authoritative_state": surface.get("authoritative_state"),
                "stable_end_state": surface.get("stable_end_state"),
                "surface_note": surface.get("surface_note"),
                "user_nudge_required": surface.get("user_nudge_required"),
            },
        })
    return events


def derive_lifecycle_state(launcher_state: dict[str, Any]) -> str:
    closeout = launcher_state.get("closeout") or {}
    runtime = launcher_state.get("runtime_consistency") or {}
    surface = launcher_state.get("surface_consistency") or {}
    progress = launcher_state.get("progress") or {}
    if closeout.get("closed_out") and not runtime.get("effective_runtime_active"):
        return surface.get("authoritative_state") or "completed"
    if progress.get("history_count"):
        return "in_progress"
    if launcher_state.get("launch_requested"):
        return "launched"
    return "queued"


def build_signals(launcher_state: dict[str, Any]) -> dict[str, Any]:
    progress = launcher_state.get("progress") or {}
    closeout = launcher_state.get("closeout") or {}
    runtime = launcher_state.get("runtime_consistency") or {}
    visible = launcher_state.get("visible_broadcast") or {}
    surface = launcher_state.get("surface_consistency") or {}
    packet = launcher_state.get("handoff_packet") or {}
    discipline = {
        "plan_required": closeout.get("plan_required") or packet.get("plan_required"),
        "verification_required": closeout.get("verification_required") or packet.get("verification_required"),
        "acceptance_level": closeout.get("acceptance_level") or packet.get("acceptance_level"),
        "planned": closeout.get("planned") if closeout.get("planned") is not None else packet.get("planned"),
        "verified": closeout.get("verified") if closeout.get("verified") is not None else packet.get("verified"),
        "delivered": closeout.get("delivered") if closeout.get("delivered") is not None else packet.get("delivered"),
    }
    return {
        "queue": {
            "path": normalize_path(launcher_state.get("queue_path")),
            "current_state": infer_queue_state(launcher_state),
            "launch_transition": ((launcher_state.get("effects") or {}).get("queue_transition")),
            "closeout_transition": closeout.get("queue_transition"),
            "done_line": closeout.get("queue_done_line"),
        },
        "progress": {
            "current_milestone": progress.get("current_milestone"),
            "current_status": progress.get("current_status"),
            "current_note": progress.get("current_note"),
            "history_count": progress.get("history_count", 0),
            "updated_at": progress.get("updated_at"),
            "progress_state_path": normalize_path(progress.get("progress_state_path")),
            "intra_milestone_broadcast": progress.get("intra_milestone_broadcast"),
        },
        "closeout": {
            "closed_out": bool(closeout.get("closed_out")),
            "closed_out_at": closeout.get("closed_out_at"),
            "doc_url": closeout.get("doc_url"),
            "closeout_state_path": normalize_path(closeout.get("closeout_state_path")),
        },
        "runtime": {
            "result": runtime.get("result"),
            "reason": runtime.get("reason"),
            "reconciled": runtime.get("reconciled"),
            "effective_runtime_active": runtime.get("effective_runtime_active"),
            "registry_path": normalize_path(runtime.get("registry_path")),
            "matched_run": runtime.get("matched_run"),
        },
        "visible": {
            "progress_sent": bool(((visible.get("progress") or {}).get("last_sent"))),
            "progress_last_announced_event_index": ((visible.get("progress") or {}).get("last_announced_event_index")),
            "progress_last_reply_mode": ((visible.get("progress") or {}).get("last_reply_mode")),
            "progress_last_replay_mode": ((visible.get("progress") or {}).get("last_replay_mode")),
            "progress_last_replay_reason": ((visible.get("progress") or {}).get("last_replay_reason")),
            "progress_last_replay_elapsed_seconds": ((visible.get("progress") or {}).get("last_replay_elapsed_seconds")),
            "closeout_sent": bool(((visible.get("closeout") or {}).get("last_sent"))),
            "closeout_last_reply_mode": ((visible.get("closeout") or {}).get("last_reply_mode")),
            "closeout_last_signature": ((visible.get("closeout") or {}).get("last_announced_signature")),
        },
        "surface": {
            "authoritative_state": surface.get("authoritative_state"),
            "stable_end_state": surface.get("stable_end_state"),
            "surface_note": surface.get("surface_note"),
            "user_nudge_required": surface.get("user_nudge_required"),
        },
        "discipline": discipline,
    }


def build_task_ledger(launcher_state: dict[str, Any], launcher_state_path: Path, task_ledger_path: Path) -> dict[str, Any]:
    events = []
    for maybe_event in [build_launch_event(launcher_state), *build_progress_events(launcher_state), *build_closeout_events(launcher_state), *build_visible_events(launcher_state)]:
        if maybe_event:
            events.append(maybe_event)
    for index, event in enumerate(events, start=1):
        event.setdefault("event_index", index)
    signals = build_signals(launcher_state)
    current = {
        "lifecycle_state": derive_lifecycle_state(launcher_state),
        "queue_state": signals["queue"]["current_state"],
        "current_milestone": signals["progress"].get("current_milestone"),
        "current_status": signals["progress"].get("current_status"),
        "closeout_closed_out": signals["closeout"].get("closed_out"),
        "runtime_effective_active": signals["runtime"].get("effective_runtime_active"),
        "visible_progress_sent": signals["visible"].get("progress_sent"),
        "visible_closeout_sent": signals["visible"].get("closeout_sent"),
        "authoritative_surface_state": signals["surface"].get("authoritative_state"),
        "stable_end_state": signals["surface"].get("stable_end_state"),
        "user_nudge_required": signals["surface"].get("user_nudge_required"),
        "plan_required": signals["discipline"].get("plan_required"),
        "verification_required": signals["discipline"].get("verification_required"),
        "acceptance_level": signals["discipline"].get("acceptance_level"),
        "planned": signals["discipline"].get("planned"),
        "verified": signals["discipline"].get("verified"),
        "delivered": signals["discipline"].get("delivered"),
    }
    updated_at = earliest(
        ((launcher_state.get("visible_broadcast") or {}).get("closeout") or {}).get("last_attempted_at"),
        ((launcher_state.get("visible_broadcast") or {}).get("progress") or {}).get("last_attempted_at"),
        ((launcher_state.get("surface_consistency") or {}).get("updated_at")),
        ((launcher_state.get("runtime_consistency") or {}).get("reconciled_at")),
        ((launcher_state.get("closeout") or {}).get("closed_out_at")),
        ((launcher_state.get("progress") or {}).get("updated_at")),
    )
    return {
        "ok": True,
        "task_ledger_version": TASK_LEDGER_VERSION,
        "updated_at": updated_at,
        "identity": build_identity(launcher_state, launcher_state_path, task_ledger_path),
        "sources": build_sources(launcher_state, launcher_state_path, task_ledger_path),
        "boundary": {
            "rule": "queue/progress/closeout/runtime/visible remain independent write surfaces; task-ledger-v2 is the shared read-model / single readable truth source.",
            "write_owner": "shared orchestration-frontdoor runners",
        },
        "current": current,
        "signals": signals,
        "timeline": events,
    }


def refresh_task_ledger(launcher_state: dict[str, Any], launcher_state_path: Path, *, explicit_path: str | None = None, write: bool = False) -> dict[str, Any]:
    task_ledger_path = resolve_task_ledger_path(launcher_state_path, explicit=explicit_path)
    ledger = build_task_ledger(launcher_state, launcher_state_path, task_ledger_path)
    launcher_state["task_ledger"] = {
        "task_ledger_version": TASK_LEDGER_VERSION,
        "task_ledger_path": str(task_ledger_path),
        "updated_at": ledger.get("updated_at"),
        "lifecycle_state": (ledger.get("current") or {}).get("lifecycle_state"),
        "queue_state": (ledger.get("current") or {}).get("queue_state"),
        "current_milestone": (ledger.get("current") or {}).get("current_milestone"),
        "closeout_closed_out": (ledger.get("current") or {}).get("closeout_closed_out"),
        "visible_closeout_sent": (ledger.get("current") or {}).get("visible_closeout_sent"),
        "plan_required": (ledger.get("current") or {}).get("plan_required"),
        "verification_required": (ledger.get("current") or {}).get("verification_required"),
        "acceptance_level": (ledger.get("current") or {}).get("acceptance_level"),
        "planned": (ledger.get("current") or {}).get("planned"),
        "verified": (ledger.get("current") or {}).get("verified"),
        "delivered": (ledger.get("current") or {}).get("delivered"),
    }
    if write:
        save_json(task_ledger_path, ledger)
    return ledger


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--launcher-state", required=True, help="Path to subagent launcher state JSON")
    parser.add_argument("--task-ledger", help="Optional explicit task-ledger JSON path")
    parser.add_argument("--write", action="store_true", help="Persist the task-ledger JSON and refresh launcher_state.task_ledger")
    args = parser.parse_args()

    launcher_state_path = Path(args.launcher_state).resolve()
    launcher_state = load_json(launcher_state_path)
    ledger = refresh_task_ledger(launcher_state, launcher_state_path, explicit_path=args.task_ledger, write=args.write)
    if args.write:
        save_json(launcher_state_path, launcher_state)
    print(json.dumps(ledger, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
