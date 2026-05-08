#!/usr/bin/env python3
import argparse
import json
import re
import sys
import uuid
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from queue_execution_bridge import choose_candidate, parse_queue_file
from subagent_handoff_runner import (
    build_spawn_message,
    list_sessions,
    resolve_parent_session,
    send_spawn_message,
    wait_for_child_session,
)
from subagent_visible_bridge import announce_supervisor

SUPERVISOR_VERSION = "subagent-orphan-supervisor-v1"
COMPLETE_STATUSES = {"done", "complete", "completed", "success", "succeeded"}
UNSAFE_PATTERNS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"\bemail\b",
        r"\btweet\b",
        r"\bpost\b",
        r"\bpublish\b",
        r"\bsend message\b",
        r"\breply message\b",
        r"\bdelete\b",
        r"\bremove\b",
        r"发送消息",
        r"发消息",
        r"回复消息",
        r"发帖",
        r"发布到",
        r"推送到",
        r"删除",
    ]
]


def now_shanghai_iso() -> str:
    return datetime.now(ZoneInfo("Asia/Shanghai")).isoformat()


def load_json(path_str: str):
    return json.loads(Path(path_str).resolve().read_text(encoding="utf-8"))


def save_json(path_str: str, payload: dict):
    path = Path(path_str).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def resolve_supervisor_state_path(launcher_state_path: Path, explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    stem = launcher_state_path.stem.replace("launcher-state", "supervisor-state")
    if stem == launcher_state_path.stem:
        stem = f"{launcher_state_path.stem}-supervisor"
    return launcher_state_path.with_name(f"{stem}.json")


def resolve_registry_path(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    return Path.home() / ".openclaw" / "subagents" / "runs.json"


def resolve_session_state_path(explicit: str | None, launcher_state: dict) -> Path | None:
    if explicit:
        return Path(explicit).resolve()
    progress = launcher_state.get("progress") or {}
    current = progress.get("session_state_path")
    if current:
        return Path(current).resolve()
    closeout = launcher_state.get("closeout") or {}
    current = closeout.get("session_state_path")
    if current:
        return Path(current).resolve()
    return None


def load_progress_payload(explicit: str | None, launcher_state_path: Path, launcher_state: dict):
    embedded = dict(launcher_state.get("progress") or {})
    explicit_path = Path(explicit).resolve() if explicit else None
    configured_path = None
    if embedded.get("progress_state_path"):
        configured_path = Path(embedded["progress_state_path"]).resolve()

    if explicit_path:
        if not explicit_path.exists():
            raise FileNotFoundError(f"progress-state not found: {explicit_path}")
        payload = load_json(str(explicit_path))
        return payload.get("progress") or payload, explicit_path, "progress-state"

    if configured_path and configured_path.exists():
        payload = load_json(str(configured_path))
        return payload.get("progress") or payload, configured_path, "progress-state"

    if embedded:
        return embedded, configured_path, "launcher-state.progress"

    raise ValueError(f"no progress payload available for launcher-state: {launcher_state_path}")


def load_queue_entry(queue_path: Path, title: str):
    text = queue_path.read_text(encoding="utf-8")
    _lines, sections = parse_queue_file(text)
    entry = choose_candidate(sections, title=title)
    if entry is None:
        raise ValueError(f"queue entry not found: {title}")
    return entry


def load_registry_runs(registry_path: Path) -> dict:
    payload = load_json(str(registry_path))
    runs = payload.get("runs")
    if not isinstance(runs, dict):
        raise ValueError(f"invalid subagent registry: {registry_path}")
    return runs


def normalize_status(value: str | None) -> str:
    return (value or "").strip().lower().replace("-", "_").replace(" ", "_")


def is_complete_status(value: str | None) -> bool:
    return normalize_status(value) in COMPLETE_STATUSES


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


def resolve_current_run(runs: dict, child_session_key: str | None):
    if not child_session_key:
        raise ValueError("launcher-state missing child_session_key")
    matches = [entry for entry in runs.values() if entry.get("childSessionKey") == child_session_key]
    if not matches:
        raise ValueError(f"no registry run found for child session: {child_session_key}")
    active_matches = [entry for entry in matches if entry.get("endedAt") is None]
    if len(active_matches) == 1:
        return active_matches[0], "child-session-key"
    if len(active_matches) > 1:
        active_matches.sort(key=lambda item: item.get("startedAt") or item.get("createdAt") or 0, reverse=True)
        return active_matches[0], "child-session-key-active-latest"
    matches.sort(key=lambda item: item.get("startedAt") or item.get("createdAt") or 0, reverse=True)
    return matches[0], "child-session-key-latest"


def assess_resume_safety(entry: dict, packet: dict, *, allow_unsafe: bool):
    if allow_unsafe:
        return True, "unsafe-side-effects override enabled"
    sample = "\n".join(
        [
            entry.get("title", ""),
            packet.get("goal", ""),
            packet.get("handoff", ""),
            packet.get("reply", ""),
            packet.get("task_text", ""),
        ]
    )
    for pattern in UNSAFE_PATTERNS:
        if pattern.search(sample):
            return False, f"resume may repeat uncontrolled external side effect: pattern={pattern.pattern}"
    return True, "no obvious external side effects detected"


def write_blocked_session_state(path: Path, *, title: str, launcher_state_path: Path, supervisor_state_path: Path, reason: str):
    lines = [
        "# SESSION-STATE.md",
        "",
        "## 当前任务",
        f"通过 orphan supervisor 接力：{title}",
        "",
        "## Supervisor Snapshot",
        f"- Launcher State: `{launcher_state_path}`",
        f"- Supervisor State: `{supervisor_state_path}`",
        "- Decision: `blocked`",
        f"- Reason: {reason}",
        "",
        "## 当前断点",
        f"- {reason}",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_session_state(
    path: Path,
    *,
    title: str,
    queue_path: Path,
    launcher_state_path: Path,
    supervisor_state_path: Path,
    queue_entry: dict,
    decision: dict,
    progress_payload: dict,
    current_run: dict,
):
    lines = [
        "# SESSION-STATE.md",
        "",
        "## 当前任务",
        f"通过 orphan supervisor 接力：{title}",
        "",
        "## Supervisor Snapshot",
        f"- Queue: `{queue_path}`",
        f"- Launcher State: `{launcher_state_path}`",
        f"- Supervisor State: `{supervisor_state_path}`",
        f"- Queue Section: `{queue_entry.get('section')}`",
        f"- Decision: `{decision.get('decision')}`",
        f"- Reason: {decision.get('reason')}",
        f"- Active Subagents: `{decision.get('active_subagents')}`",
        f"- Current Milestone: `{progress_payload.get('current_milestone') or 'unknown'}`",
        f"- Current Status: `{progress_payload.get('current_status') or 'unknown'}`",
        f"- Current Run: `{current_run.get('runId')}`",
        f"- Current Child Session: `{current_run.get('childSessionKey')}`",
        f"- Current Run EndedAt: `{current_run.get('endedAt')}`",
        "",
        "## 当前目标",
        f"- {decision.get('goal') or title}",
        "",
        "## 当前断点",
        f"- {progress_payload.get('current_milestone') or 'unknown milestone'}",
        f"- {progress_payload.get('current_note') or queue_entry.get('meta', {}).get('checkpoint') or '等待下一里程碑切换'}",
        "",
        "## 下一动作",
        f"- {decision.get('next_action') or '等待后续执行'}",
        "",
        "## 完成定义",
        f"- {decision.get('done') or '完成 queue 条目定义的交付'}",
        "",
        "## Return-to-main",
        f"- {decision.get('return_to_main') or '回报当前阶段与关键结果'}",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_result(
    *,
    launcher_state_path: Path,
    queue_path: Path,
    registry_path: Path,
    supervisor_state_path: Path,
    session_state_path: Path | None,
    launcher_state: dict,
    queue_entry: dict | None,
    progress_payload: dict | None,
    progress_source: str | None,
    progress_state_path: Path | None,
    current_run: dict | None,
    current_run_source: str | None,
    active_subagents: int,
    decision: str,
    reason: str,
    safety_reason: str,
    resumed: dict | None,
):
    packet = launcher_state.get("handoff_packet") or {}
    return {
        "ok": True,
        "supervisor_version": SUPERVISOR_VERSION,
        "launcher_state_path": str(launcher_state_path),
        "queue_path": str(queue_path),
        "registry_path": str(registry_path),
        "supervisor_state_path": str(supervisor_state_path),
        "session_state_path": str(session_state_path) if session_state_path else None,
        "selected_title": launcher_state.get("selected_title") or packet.get("title"),
        "runtime": (queue_entry or {}).get("meta", {}).get("runtime") or packet.get("runtime"),
        "queue": {
            "section": (queue_entry or {}).get("section"),
            "checked": (queue_entry or {}).get("checked"),
            "runtime": (queue_entry or {}).get("meta", {}).get("runtime"),
        },
        "progress": {
            "source": progress_source,
            "progress_state_path": str(progress_state_path) if progress_state_path else None,
            "current_milestone": (progress_payload or {}).get("current_milestone"),
            "current_status": (progress_payload or {}).get("current_status"),
            "current_note": (progress_payload or {}).get("current_note"),
            "updated_at": (progress_payload or {}).get("updated_at"),
            "history_count": (progress_payload or {}).get("history_count"),
        },
        "current_run": {
            "source": current_run_source,
            "run_id": (current_run or {}).get("runId"),
            "child_session_key": (current_run or {}).get("childSessionKey"),
            "requester_session_key": (current_run or {}).get("requesterSessionKey"),
            "started_at": (current_run or {}).get("startedAt"),
            "ended_at": (current_run or {}).get("endedAt"),
        },
        "active_subagents": active_subagents,
        "milestone_complete": is_complete_status((progress_payload or {}).get("current_status")) or bool((launcher_state.get("closeout") or {}).get("closed_out")),
        "decision": decision,
        "reason": reason,
        "resume_safety": safety_reason,
        "resumed": resumed,
        "writes": {
            "launcher_state_updated": False,
            "supervisor_state_written": False,
            "session_state_updated": False,
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--launcher-state", required=True, help="Path to launcher-state JSON")
    parser.add_argument("--queue", help="Override queue path")
    parser.add_argument("--progress-state", help="Override progress-state path")
    parser.add_argument("--session-state", help="Override SESSION-STATE path")
    parser.add_argument("--registry", help="Override subagent runs registry path")
    parser.add_argument("--supervisor-state", help="Path to write supervisor-state JSON")
    parser.add_argument(
        "--resume-mode",
        choices=["chat-send", "mock"],
        help="When decision=resume, actually relaunch the task through chat.send or a mock launch",
    )
    parser.add_argument("--timeout-ms", type=int, default=15000, help="chat.send timeoutMs")
    parser.add_argument("--wait-seconds", type=int, default=15, help="Seconds to wait for a visible child session")
    parser.add_argument(
        "--announce-mode",
        choices=["auto", "chat-send", "mock", "none"],
        default="auto",
        help="Visible broadcast mode for supervisor resume/blocked decisions (default: auto)",
    )
    parser.add_argument("--deliver", action="store_true", help="Allow delivered broadcast into the parent session (default: false in CLI, true under auto write path)")
    parser.add_argument("--allow-unsafe-resume", action="store_true", help="Allow resume even if the task text looks externally side-effectful")
    parser.add_argument("--write", action="store_true", help="Persist launcher-state / supervisor-state / SESSION-STATE")
    args = parser.parse_args()

    launcher_state_path = Path(args.launcher_state).resolve()
    launcher_state = load_json(str(launcher_state_path))
    packet = launcher_state.get("handoff_packet") or {}
    title = launcher_state.get("selected_title") or packet.get("title")
    if not title:
        raise ValueError("launcher-state missing selected_title")

    queue_path = Path(args.queue or launcher_state.get("queue_path") or "tasks/QUEUE.md").resolve()
    registry_path = resolve_registry_path(args.registry)
    supervisor_state_path = resolve_supervisor_state_path(launcher_state_path, args.supervisor_state)
    session_state_path = resolve_session_state_path(args.session_state, launcher_state)

    state_resolution_error = None
    queue_entry = None
    progress_payload = None
    progress_state_path = None
    progress_source = None
    current_run = None
    current_run_source = None
    active_subagents = 0
    closeout = launcher_state.get("closeout") or {}
    milestone_complete = False
    safety_reason = "state resolution not completed"

    try:
        queue_entry = load_queue_entry(queue_path, title)
        progress_payload, progress_state_path, progress_source = load_progress_payload(args.progress_state, launcher_state_path, launcher_state)
        runs = load_registry_runs(registry_path)
        current_run, current_run_source = resolve_current_run(runs, launcher_state.get("child_session_key"))
        active_subagents = (0 if current_run.get("endedAt") is not None else 1) + count_active_descendants(runs, current_run.get("childSessionKey"))
        milestone_complete = is_complete_status(progress_payload.get("current_status")) or bool(closeout.get("closed_out"))
        _safe_to_resume, safety_reason = assess_resume_safety(queue_entry, packet, allow_unsafe=args.allow_unsafe_resume)
    except Exception as exc:
        state_resolution_error = str(exc)
        _safe_to_resume = False

    decision = "no_op"
    reason = "task still active or no supervisor action required"

    runtime = (queue_entry.get("meta", {}).get("runtime") or packet.get("runtime") or "").strip().lower() if queue_entry else (packet.get("runtime") or "").strip().lower()

    if state_resolution_error:
        decision = "blocked"
        reason = f"unable to reliably resolve queue/progress/registry state: {state_resolution_error}"
    elif runtime != "subagent":
        decision = "blocked"
        reason = f"unsupported runtime for orphan supervisor: {runtime or 'unknown'}"
    elif queue_entry.get("section") == "Done" or queue_entry.get("checked") or closeout.get("closed_out"):
        decision = "no_op"
        reason = "queue item already settled / closed out"
    elif queue_entry.get("section") == "Blocked":
        decision = "no_op"
        reason = "queue item is already blocked"
    elif queue_entry.get("section") != "In Progress":
        decision = "no_op"
        reason = f"queue item is {queue_entry.get('section')}; orphan supervisor only acts on In Progress"
    elif active_subagents > 0:
        decision = "no_op"
        reason = f"task still has active subagents: {active_subagents}"
    elif milestone_complete:
        decision = "no_op"
        reason = "current milestone already complete; this is not an orphaned in-progress continuation gap"
    elif not _safe_to_resume:
        decision = "blocked"
        reason = safety_reason
    else:
        decision = "resume"
        reason = "detected orphaned In Progress state: queue=In Progress, active_subagents=0, milestone incomplete"

    resumed = None
    if decision == "resume" and args.resume_mode:
        agent_id = launcher_state.get("agent_id") or packet.get("agent_id")
        if not agent_id:
            raise ValueError("launcher-state missing agent_id")
        parent_session = resolve_parent_session(
            agent_id=agent_id,
            parent_session_key=launcher_state.get("parent_session_key") or packet.get("parent_session_key_hint"),
            parent_session_id=launcher_state.get("parent_session_id"),
        )
        parent_session_key = parent_session.get("key")
        parent_session_id = parent_session.get("sessionId")
        spawn_message = build_spawn_message(agent_id, packet.get("task_text", ""))

        if args.resume_mode == "mock":
            resumed = {
                "mode": "mock",
                "send_result": {"runId": f"mock-resume-{uuid.uuid4()}", "status": "started", "mock": True},
                "child_session_key": f"agent:{agent_id}:subagent:mock-{uuid.uuid4()}",
                "child_session_id": f"mock-{uuid.uuid4()}",
                "child_visible": True,
                "parent_session_key": parent_session_key,
                "parent_session_id": parent_session_id,
                "spawn_message_preview": spawn_message,
            }
        else:
            before_sessions = list_sessions(agent_id)
            before_subagent_keys = {s.get("key") for s in before_sessions if ":subagent:" in s.get("key", "")}
            send_result = send_spawn_message(
                session_key=parent_session_key,
                message=spawn_message,
                deliver=False,
                timeout_ms=args.timeout_ms,
            )
            child_session, _latest_sessions = wait_for_child_session(agent_id, before_subagent_keys, args.wait_seconds)
            resumed = {
                "mode": "chat-send",
                "send_result": send_result,
                "child_session_key": child_session.get("key") if child_session else None,
                "child_session_id": child_session.get("sessionId") if child_session else None,
                "child_visible": bool(child_session),
                "parent_session_key": parent_session_key,
                "parent_session_id": parent_session_id,
                "spawn_message_preview": spawn_message,
            }

    announce_deliver = True if args.announce_mode == "auto" else bool(args.deliver)

    result = build_result(
        launcher_state_path=launcher_state_path,
        queue_path=queue_path,
        registry_path=registry_path,
        supervisor_state_path=supervisor_state_path,
        session_state_path=session_state_path,
        launcher_state=launcher_state,
        queue_entry=queue_entry,
        progress_payload=progress_payload,
        progress_source=progress_source,
        progress_state_path=progress_state_path,
        current_run=current_run,
        current_run_source=current_run_source,
        active_subagents=active_subagents,
        decision=decision,
        reason=reason,
        safety_reason=safety_reason,
        resumed=resumed,
    )
    result["broadcast"] = {
        "announce_mode": args.announce_mode,
        "deliver": announce_deliver,
        "sent": False,
        "reason": "write not requested",
    }

    if args.write:
        supervisor_payload = dict(launcher_state.get("supervisor") or {})
        history = list(supervisor_payload.get("history") or [])
        event = {
            "checked_at": now_shanghai_iso(),
            "decision": decision,
            "reason": reason,
            "active_subagents": active_subagents,
            "current_milestone": (progress_payload or {}).get("current_milestone"),
            "current_status": (progress_payload or {}).get("current_status"),
            "queue_section": (queue_entry or {}).get("section"),
            "resume_safety": safety_reason,
            "resumed": resumed,
        }
        history.append(event)
        supervisor_payload.update(
            {
                "supervisor_version": SUPERVISOR_VERSION,
                "updated_at": event["checked_at"],
                "decision": decision,
                "reason": reason,
                "queue_path": str(queue_path),
                "queue_section": (queue_entry or {}).get("section"),
                "progress_source": progress_source,
                "progress_state_path": str(progress_state_path) if progress_state_path else None,
                "current_milestone": (progress_payload or {}).get("current_milestone"),
                "current_status": (progress_payload or {}).get("current_status"),
                "current_note": (progress_payload or {}).get("current_note"),
                "current_run_id": (current_run or {}).get("runId"),
                "current_child_session_key": (current_run or {}).get("childSessionKey"),
                "active_subagents": active_subagents,
                "orphaned": decision == "resume",
                "resume_count": sum(1 for item in history if item.get("decision") == "resume"),
                "history": history,
            }
        )
        launcher_state["supervisor"] = supervisor_payload
        if resumed:
            launcher_state["parent_session_key"] = resumed.get("parent_session_key") or launcher_state.get("parent_session_key")
            launcher_state["parent_session_id"] = resumed.get("parent_session_id") or launcher_state.get("parent_session_id")
            launcher_state["launch_method"] = "chat.send"
            launcher_state["launch_requested"] = True
            launcher_state["send_result"] = resumed.get("send_result")
            if resumed.get("child_session_key"):
                launcher_state["previous_child_session_key"] = launcher_state.get("child_session_key")
                launcher_state["child_session_key"] = resumed["child_session_key"]
            if resumed.get("child_session_id"):
                launcher_state["previous_child_session_id"] = launcher_state.get("child_session_id")
                launcher_state["child_session_id"] = resumed["child_session_id"]
            if resumed.get("spawn_message_preview"):
                launcher_state["spawn_message_preview"] = resumed["spawn_message_preview"]

        result["broadcast"] = announce_supervisor(
            launcher_state,
            result,
            mode=args.announce_mode,
            deliver=announce_deliver,
            timeout_ms=args.timeout_ms,
        )

        save_json(str(launcher_state_path), launcher_state)
        result["writes"]["launcher_state_updated"] = True

        save_json(str(supervisor_state_path), result)
        result["writes"]["supervisor_state_written"] = True

        if session_state_path:
            if state_resolution_error:
                write_blocked_session_state(
                    session_state_path,
                    title=title,
                    launcher_state_path=launcher_state_path,
                    supervisor_state_path=supervisor_state_path,
                    reason=reason,
                )
            else:
                write_session_state(
                    session_state_path,
                    title=title,
                    queue_path=queue_path,
                    launcher_state_path=launcher_state_path,
                    supervisor_state_path=supervisor_state_path,
                    queue_entry=queue_entry,
                    decision={
                        "decision": decision,
                        "reason": reason,
                        "active_subagents": active_subagents,
                        "goal": packet.get("goal"),
                        "done": packet.get("done"),
                        "return_to_main": packet.get("return_to_main") or packet.get("reply"),
                        "next_action": (
                            "已触发 resume handoff，等待新 child session 接力"
                            if resumed
                            else "等待显式 resume 或后续 closeout / progress 动作"
                        ),
                    },
                    progress_payload=progress_payload or {},
                    current_run=current_run or {},
                )
            result["writes"]["session_state_updated"] = True

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
