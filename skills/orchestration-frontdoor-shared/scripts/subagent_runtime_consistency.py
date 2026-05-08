#!/usr/bin/env python3
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

RUNTIME_CONSISTENCY_VERSION = "subagent-runtime-consistency-v1"


def now_shanghai_iso() -> str:
    return datetime.now(ZoneInfo("Asia/Shanghai")).isoformat()


def now_ms() -> int:
    return int(datetime.now(ZoneInfo("Asia/Shanghai")).timestamp() * 1000)


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def resolve_registry_path(explicit: str | None = None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    return Path.home() / ".openclaw" / "subagents" / "runs.json"


def parse_timestamp_ms(value) -> int | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value).strip()
    if not text:
        return None
    if text.isdigit():
        return int(text)
    try:
        return int(datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp() * 1000)
    except Exception:
        return None


def count_active_descendants(runs: dict, requester_session_key: str | None) -> int:
    if not requester_session_key:
        return 0
    total = 0
    for entry in runs.values():
        if entry.get("requesterSessionKey") != requester_session_key:
            continue
        if entry.get("endedAt") is None:
            total += 1
        total += count_active_descendants(runs, entry.get("childSessionKey"))
    return total


def resolve_registry_run(runs: dict, child_session_key: str | None):
    if not child_session_key:
        return None, "missing-child-session-key"
    matches = [entry for entry in runs.values() if entry.get("childSessionKey") == child_session_key]
    if not matches:
        return None, "no-registry-match"
    active_matches = [entry for entry in matches if entry.get("endedAt") is None]
    if len(active_matches) == 1:
        return active_matches[0], "child-session-key-active"
    if len(active_matches) > 1:
        active_matches.sort(key=lambda item: item.get("startedAt") or item.get("createdAt") or 0, reverse=True)
        return active_matches[0], "child-session-key-active-latest"
    matches.sort(key=lambda item: item.get("startedAt") or item.get("createdAt") or 0, reverse=True)
    return matches[0], "child-session-key-latest"


def snapshot_entry(entry: dict | None):
    if not entry:
        return None
    return {
        "run_id": entry.get("runId"),
        "child_session_key": entry.get("childSessionKey"),
        "requester_session_key": entry.get("requesterSessionKey"),
        "started_at": entry.get("startedAt"),
        "ended_at": entry.get("endedAt"),
        "ended_reason": entry.get("endedReason"),
        "outcome": entry.get("outcome"),
        "cleanup_handled": entry.get("cleanupHandled"),
        "cleanup_completed_at": entry.get("cleanupCompletedAt"),
        "closeout_reconciled_at": entry.get("closeoutReconciledAt"),
        "closeout_reconcile_version": entry.get("closeoutReconcileVersion"),
    }


def build_runtime_result(*, registry_path: Path, launcher_state: dict, result: str, reason: str, run: dict | None, run_source: str, descendant_active_count: int, ended_at_candidate: int | None, reconciled_at: str | None = None, reconciled: bool = False, payload_before: dict | None = None, payload_after: dict | None = None):
    closeout = launcher_state.get("closeout") or {}
    return {
        "ok": True,
        "runtime_consistency_version": RUNTIME_CONSISTENCY_VERSION,
        "result": result,
        "reason": reason,
        "registry_path": str(registry_path),
        "child_session_key": launcher_state.get("child_session_key"),
        "closeout_closed_out": bool(closeout.get("closed_out")),
        "closeout_closed_out_at": closeout.get("closed_out_at"),
        "final_message_timestamp": closeout.get("child_result_final_message_timestamp"),
        "matched_run_source": run_source,
        "matched_run": snapshot_entry(run),
        "descendant_active_count": descendant_active_count,
        "ended_at_candidate": ended_at_candidate,
        "reconciled": reconciled,
        "reconciled_at": reconciled_at,
        "before": payload_before,
        "after": payload_after,
        "effective_runtime_active": bool(run and payload_after and payload_after.get("ended_at") is None),
    }


def reconcile_runtime_registry(launcher_state: dict, *, registry: str | None = None, final_message_timestamp=None, write: bool = False):
    registry_path = resolve_registry_path(registry)
    closeout = launcher_state.get("closeout") or {}
    if not closeout.get("closed_out"):
        return build_runtime_result(
            registry_path=registry_path,
            launcher_state=launcher_state,
            result="skipped",
            reason="launcher-state not closed out",
            run=None,
            run_source="closeout-guard",
            descendant_active_count=0,
            ended_at_candidate=None,
        )

    if not registry_path.exists():
        return build_runtime_result(
            registry_path=registry_path,
            launcher_state=launcher_state,
            result="missing-registry",
            reason="subagent runtime registry not found",
            run=None,
            run_source="registry-missing",
            descendant_active_count=0,
            ended_at_candidate=None,
        )

    payload = load_json(registry_path)
    runs = payload.get("runs")
    if not isinstance(runs, dict):
        return build_runtime_result(
            registry_path=registry_path,
            launcher_state=launcher_state,
            result="invalid-registry",
            reason="subagent runtime registry payload is invalid",
            run=None,
            run_source="registry-invalid",
            descendant_active_count=0,
            ended_at_candidate=None,
        )

    run, run_source = resolve_registry_run(runs, launcher_state.get("child_session_key"))
    if not run:
        return build_runtime_result(
            registry_path=registry_path,
            launcher_state=launcher_state,
            result="missing-run",
            reason="no registry run matches child session key",
            run=None,
            run_source=run_source,
            descendant_active_count=0,
            ended_at_candidate=None,
        )

    descendant_active_count = count_active_descendants(runs, run.get("childSessionKey"))
    ended_at_candidate = (
        parse_timestamp_ms(final_message_timestamp)
        or parse_timestamp_ms(closeout.get("child_result_final_message_timestamp"))
        or parse_timestamp_ms(closeout.get("closed_out_at"))
        or now_ms()
    )
    before = snapshot_entry(run)

    if descendant_active_count > 0:
        return build_runtime_result(
            registry_path=registry_path,
            launcher_state=launcher_state,
            result="blocked",
            reason=f"child session still has active descendants: {descendant_active_count}",
            run=run,
            run_source=run_source,
            descendant_active_count=descendant_active_count,
            ended_at_candidate=ended_at_candidate,
            payload_before=before,
            payload_after=before,
        )

    already_finished = run.get("endedAt") is not None and run.get("cleanupCompletedAt") is not None
    if already_finished:
        return build_runtime_result(
            registry_path=registry_path,
            launcher_state=launcher_state,
            result="already-finished",
            reason="registry run already finished before closeout reconciliation",
            run=run,
            run_source=run_source,
            descendant_active_count=0,
            ended_at_candidate=ended_at_candidate,
            payload_before=before,
            payload_after=before,
        )

    mutated = False
    if run.get("endedAt") is None:
        run["endedAt"] = ended_at_candidate
        mutated = True
    if run.get("outcome") != {"status": "ok"}:
        run["outcome"] = {"status": "ok"}
        mutated = True
    if run.get("endedReason") != "subagent-complete":
        run["endedReason"] = "subagent-complete"
        mutated = True
    if run.get("cleanupHandled") is not True:
        run["cleanupHandled"] = True
        mutated = True
    cleanup_completed_at = run.get("cleanupCompletedAt")
    if cleanup_completed_at is None:
        cleanup_completed_at = now_ms()
        run["cleanupCompletedAt"] = cleanup_completed_at
        mutated = True
    reconciled_at = run.get("closeoutReconciledAt") or now_shanghai_iso()
    if run.get("closeoutReconciledAt") is None:
        run["closeoutReconciledAt"] = reconciled_at
        mutated = True
    if run.get("closeoutReconcileVersion") != RUNTIME_CONSISTENCY_VERSION:
        run["closeoutReconcileVersion"] = RUNTIME_CONSISTENCY_VERSION
        mutated = True

    after = snapshot_entry(run)
    if mutated and write:
        save_json(registry_path, payload)

    result_label = "reconciled" if (mutated and write) else "would-reconcile" if mutated else "no-op"
    reason = (
        "runtime registry reconciled from closeout state"
        if (mutated and write)
        else "runtime registry would be reconciled from closeout state"
        if mutated
        else "runtime registry already matched closeout state"
    )

    return build_runtime_result(
        registry_path=registry_path,
        launcher_state=launcher_state,
        result=result_label,
        reason=reason,
        run=run,
        run_source=run_source,
        descendant_active_count=0,
        ended_at_candidate=ended_at_candidate,
        reconciled=mutated,
        reconciled_at=reconciled_at,
        payload_before=before,
        payload_after=after,
    )
