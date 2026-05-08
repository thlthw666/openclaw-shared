#!/usr/bin/env python3
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from subagent_task_ledger import refresh_task_ledger
from subagent_visible_bridge import announce_progress

PROGRESS_VERSION = "subagent-progress-runner-v1"
STATUS_SEP_RE = re.compile(r"[\s-]+")


def load_json(path_str: str):
    return json.loads(Path(path_str).resolve().read_text(encoding="utf-8"))


def save_json(path_str: str, payload: dict):
    path = Path(path_str).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def shlex_quote(text: str) -> str:
    return "'" + text.replace("'", "'\"'\"'") + "'"


def now_shanghai() -> str:
    return datetime.now(ZoneInfo("Asia/Shanghai")).isoformat()


def normalize_status(text: str | None) -> str:
    value = (text or "in_progress").strip().lower()
    value = STATUS_SEP_RE.sub("_", value)
    return value or "in_progress"


def resolve_progress_state_path(launcher_state_path: Path, explicit: str | None, existing_progress: dict):
    if explicit:
        return Path(explicit).resolve()
    current = existing_progress.get("progress_state_path")
    if current:
        return Path(current).resolve()
    stem = launcher_state_path.stem.replace("launcher-state", "progress-state")
    if stem == launcher_state_path.stem:
        stem = f"{launcher_state_path.stem}-progress"
    return launcher_state_path.with_name(f"{stem}.json")


def resolve_session_state_path(explicit: str | None, existing_progress: dict, launcher_state: dict):
    if explicit:
        return Path(explicit).resolve()
    current = existing_progress.get("session_state_path")
    if current:
        return Path(current).resolve()
    closeout = launcher_state.get("closeout") or {}
    session_state_path = closeout.get("session_state_path")
    if session_state_path:
        return Path(session_state_path).resolve()
    return None


def recommended_template(launcher_state_path: Path, progress_state_path: Path | None, session_state_path: Path | None):
    command = (
        f"python3 skills/orchestration-frontdoor/scripts/subagent_progress_runner.py "
        f"--launcher-state {shlex_quote(str(launcher_state_path))} "
        f"--milestone '<milestone>' --status in_progress --note '<note>' --write"
    )
    if progress_state_path:
        command += f" --progress-state {shlex_quote(str(progress_state_path))}"
    if session_state_path:
        command += f" --session-state {shlex_quote(str(session_state_path))}"
    return command


def write_session_state(path: Path, *, title: str, queue_path: str | None, launcher_state_path: Path, progress_state_path: Path | None, packet: dict, progress: dict, closeout: dict | None, task_ledger_summary: dict | None = None):
    latest = progress.get("latest_event") or {}
    lines = [
        "# SESSION-STATE.md",
        "",
        "## 当前任务",
        f"通过 explicit subagent progress 播报：{title}",
        "",
        "## Progress Snapshot",
        f"- Queue: `{queue_path or 'unknown'}`",
        f"- Launcher State: `{launcher_state_path}`",
        f"- Progress State: `{progress_state_path or 'not-written'}`",
        f"- 当前里程碑: `{progress.get('current_milestone') or 'unknown'}`",
        f"- 当前状态: `{progress.get('current_status') or 'unknown'}`",
        f"- 事件数: `{progress.get('history_count', 0)}`",
        f"- 更新时间: `{progress.get('updated_at') or latest.get('updated_at') or 'unknown'}`",
    ]

    if closeout:
        lines.extend(
            [
                f"- Closeout State: `{closeout.get('closeout_state_path') or 'not-configured'}`",
                f"- Closeout Runner: `{closeout.get('runner_command') or 'not-configured'}`",
            ]
        )
    if task_ledger_summary:
        lines.extend(
            [
                f"- Task Ledger: `{task_ledger_summary.get('task_ledger_path')}`",
                f"- Ledger Lifecycle: `{task_ledger_summary.get('lifecycle_state') or 'unknown'}`",
            ]
        )

    replay_policy = progress.get('intra_milestone_broadcast') or {}
    if replay_policy.get('enabled'):
        lines.extend(
            [
                f"- 同里程碑持续播报: `{replay_policy.get('replay_via') or 'heartbeat_bridge'}`",
                f"- 静默阈值: `{replay_policy.get('stale_after_seconds')}s`",
            ]
        )

    if packet.get('delivery_template'):
        lines.extend(
            [
                f"- Delivery Template: `{packet.get('delivery_template')}`",
            ]
        )

    delivery = packet.get('delivery') or {}
    if delivery.get('report_like'):
        lines.extend(
            [
                f"- Default Delivery: `{delivery.get('delivery_kind')}`",
                f"- Delivery Runner: `{delivery.get('runner_command_template')}`",
                f"- Reply Contract: `{(delivery.get('reply_contract') or {}).get('prefer')}`",
            ]
        )

    lines.extend(
        [
            "",
            "## 当前目标",
            f"- {packet.get('goal') or title}",
            "",
            "## 当前断点",
            f"- {latest.get('milestone') or progress.get('current_milestone') or 'unknown milestone'}",
            f"- {latest.get('note') or packet.get('checkpoint') or '等待下一里程碑切换'}",
            "",
            "## 完成定义",
            f"- {packet.get('done') or '完成 queue 条目定义的交付'}",
            "",
            "## Return-to-main",
            f"- {packet.get('return_to_main') or packet.get('reply') or '回报当前阶段与关键结果'}",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--launcher-state", required=True, help="Path to subagent launcher state JSON")
    parser.add_argument("--milestone", required=True, help="Milestone name to report")
    parser.add_argument("--status", default="in_progress", help="Milestone status (default: in_progress)")
    parser.add_argument("--note", default="", help="Optional milestone note")
    parser.add_argument("--progress-state", help="Override progress-state JSON path")
    parser.add_argument("--session-state", help="Override SESSION-STATE path")
    parser.add_argument(
        "--announce-mode",
        choices=["auto", "chat-inject", "chat-send", "mock", "none"],
        default="auto",
        help="Visible broadcast mode for main-session milestone updates (default: auto)",
    )
    parser.add_argument("--deliver", action="store_true", help="Allow delivered broadcast into the parent session (default: false in CLI, true under auto write path)")
    parser.add_argument("--timeout-ms", type=int, default=15000, help="Broadcast chat.send timeoutMs")
    parser.add_argument("--write", action="store_true", help="Actually write launcher-state / progress-state / SESSION-STATE")
    args = parser.parse_args()

    launcher_state_path = Path(args.launcher_state).resolve()
    launcher_state = load_json(str(launcher_state_path))
    existing_progress = dict(launcher_state.get("progress") or {})
    packet = launcher_state.get("handoff_packet") or {}
    closeout = launcher_state.get("closeout") or {}

    title = launcher_state.get("selected_title") or packet.get("title")
    if not title:
        raise ValueError("launcher-state missing selected_title")

    queue_path = launcher_state.get("queue_path")
    progress_state_path = resolve_progress_state_path(launcher_state_path, args.progress_state, existing_progress)
    session_state_path = resolve_session_state_path(args.session_state, existing_progress, launcher_state)
    now = now_shanghai()
    status = normalize_status(args.status)
    note = args.note.strip()

    history = list(existing_progress.get("history") or [])
    latest_existing = history[-1] if history else None
    is_noop = (
        latest_existing is not None
        and latest_existing.get("milestone") == args.milestone
        and latest_existing.get("status") == status
        and (latest_existing.get("note") or "") == note
    )

    if is_noop:
        latest_event = dict(latest_existing)
        action = "noop"
    else:
        latest_event = {
            "event_index": len(history) + 1,
            "milestone": args.milestone,
            "status": status,
            "note": note,
            "updated_at": now,
        }
        history.append(latest_event)
        action = "append"

    progress_payload = {
        "progress_version": PROGRESS_VERSION,
        "progress_state_path": str(progress_state_path),
        "session_state_path": str(session_state_path) if session_state_path else None,
        "runner_command_template": recommended_template(launcher_state_path, progress_state_path, session_state_path),
        "updated_at": latest_event.get("updated_at") or now,
        "current_milestone": latest_event.get("milestone"),
        "current_status": latest_event.get("status"),
        "current_note": latest_event.get("note", ""),
        "history_count": len(history),
        "latest_event": latest_event,
        "history": history,
    }
    if existing_progress.get("intra_milestone_broadcast"):
        progress_payload["intra_milestone_broadcast"] = dict(existing_progress.get("intra_milestone_broadcast") or {})

    announce_deliver = True if args.announce_mode == "auto" else bool(args.deliver)

    result = {
        "ok": True,
        "progress_version": PROGRESS_VERSION,
        "launcher_state_path": str(launcher_state_path),
        "queue_path": queue_path,
        "selected_title": title,
        "progress_state_path": str(progress_state_path),
        "session_state_path": str(session_state_path) if session_state_path else None,
        "progress": {
            "action": action,
            "current_milestone": progress_payload["current_milestone"],
            "current_status": progress_payload["current_status"],
            "current_note": progress_payload["current_note"],
            "updated_at": progress_payload["updated_at"],
            "history_count": progress_payload["history_count"],
            "latest_event": latest_event,
        },
        "broadcast": {
            "announce_mode": args.announce_mode,
            "deliver": announce_deliver,
            "sent": False,
            "reason": "write not requested",
        },
        "recommended_command_template": progress_payload["runner_command_template"],
        "writes": {
            "launcher_state_updated": False,
            "progress_state_written": False,
            "session_state_updated": False,
        },
    }

    if args.write:
        launcher_state["progress"] = progress_payload

        if action == "append":
            result["broadcast"] = announce_progress(
                launcher_state,
                progress_payload,
                mode=args.announce_mode,
                deliver=announce_deliver,
                timeout_ms=args.timeout_ms,
            )
        else:
            result["broadcast"] = {
                "ok": True,
                "sent": False,
                "announce_mode": args.announce_mode,
                "deliver": announce_deliver,
                "reason": "progress action noop; no new milestone to broadcast",
            }

        refresh_task_ledger(launcher_state, launcher_state_path, write=True)
        result["task_ledger"] = launcher_state.get("task_ledger")
        save_json(str(launcher_state_path), launcher_state)
        result["writes"]["launcher_state_updated"] = True

        result["writes"]["progress_state_written"] = True

        if session_state_path:
            session_state_path.parent.mkdir(parents=True, exist_ok=True)
            write_session_state(
                session_state_path,
                title=title,
                queue_path=queue_path,
                launcher_state_path=launcher_state_path,
                progress_state_path=progress_state_path,
                packet=packet,
                progress=progress_payload,
                closeout=closeout,
                task_ledger_summary=launcher_state.get("task_ledger"),
            )
            result["writes"]["session_state_updated"] = True

        save_json(str(progress_state_path), result)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
