#!/usr/bin/env python3
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from queue_execution_bridge import (
    choose_candidate,
    parse_queue_file,
    replace_entry_with_done_line,
    render_done_line,
)
from subagent_post_task_closeout import run_post_task_closeout
from subagent_runtime_consistency import reconcile_runtime_registry
from subagent_surface_consistency import build_surface_consistency
from subagent_task_ledger import refresh_task_ledger
from subagent_visible_bridge import announce_closeout

CLOSEOUT_VERSION = "subagent-closeout-runner-v2"
URL_RE = re.compile(r"https?://[^\s>]+")


def extract_agent_id_from_session_key(session_key: str | None):
    if not session_key or not session_key.startswith("agent:"):
        return None
    parts = session_key.split(":")
    if len(parts) < 2:
        return None
    return parts[1].strip() or None


def resolve_owner_contract(launcher_state: dict):
    packet = launcher_state.get("handoff_packet") or {}
    raw_owner = launcher_state.get("owner") or packet.get("owner") or {}
    owner = {}
    if isinstance(raw_owner, dict):
        for key in ["label", "agent_id", "session_key", "session_id", "source"]:
            value = raw_owner.get(key)
            if value not in (None, ""):
                owner[key] = value
    elif raw_owner not in (None, ""):
        owner["label"] = str(raw_owner)

    owner_agent_id = (
        owner.get("agent_id")
        or extract_agent_id_from_session_key(owner.get("session_key"))
        or extract_agent_id_from_session_key(launcher_state.get("parent_session_key"))
        or launcher_state.get("agent_id")
        or packet.get("agent_id")
    )
    owner["agent_id"] = owner_agent_id
    owner["session_key"] = owner.get("session_key") or launcher_state.get("parent_session_key") or packet.get("parent_session_key_hint") or (f"agent:{owner_agent_id}:main" if owner_agent_id else None)
    owner["session_id"] = owner.get("session_id") or launcher_state.get("parent_session_id")
    owner["label"] = owner.get("label") or (f"@{owner_agent_id}" if owner_agent_id else None)
    owner["source"] = owner.get("source") or ("launcher-state" if (launcher_state.get("owner") or packet.get("owner")) else "execution-agent-fallback")
    return {key: value for key, value in owner.items() if value not in (None, "")}


def load_json(path_str: str):
    return json.loads(Path(path_str).resolve().read_text(encoding="utf-8"))


def save_json(path_str: str, payload: dict):
    path = Path(path_str).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def default_session_log(agent_id: str, child_session_id: str) -> Path:
    return Path.home() / ".openclaw" / "agents" / agent_id / "sessions" / f"{child_session_id}.jsonl"


def extract_text(message: dict) -> str:
    parts = []
    for part in message.get("content", []):
        if part.get("type") == "text":
            parts.append(part.get("text", ""))
    return "".join(parts).strip()


def build_child_result(text: str, *, message_id: str | None = None, timestamp: str | None = None, assistant_message_count: int = 1) -> dict:
    clean_text = (text or "").strip()
    if not clean_text:
        raise ValueError("child result text is empty")
    urls = [match.rstrip(').,') for match in URL_RE.findall(clean_text)]
    return {
        "assistant_message_count": assistant_message_count,
        "final_message_id": message_id,
        "final_message_timestamp": timestamp,
        "final_text": clean_text,
        "final_excerpt": clean_text[:500],
        "urls": urls,
        "doc_url": urls[0] if urls else None,
    }


def parse_child_session(session_log_path: Path) -> dict:
    if not session_log_path.exists():
        raise FileNotFoundError(f"child session log not found: {session_log_path}")
    assistant_messages = []
    for raw_line in session_log_path.read_text(encoding="utf-8").splitlines():
        if not raw_line.strip():
            continue
        obj = json.loads(raw_line)
        if obj.get("type") != "message":
            continue
        message = obj.get("message", {})
        if message.get("role") != "assistant":
            continue
        text = extract_text(message)
        if not text:
            continue
        assistant_messages.append({"id": obj.get("id"), "timestamp": obj.get("timestamp"), "text": text})
    if not assistant_messages:
        raise ValueError(f"no assistant text messages found in child session log: {session_log_path}")
    final_message = assistant_messages[-1]
    return build_child_result(final_message["text"], message_id=final_message.get("id"), timestamp=final_message.get("timestamp"), assistant_message_count=len(assistant_messages))


def closeout_queue(queue_path: Path, title: str, done_line: str, write: bool) -> dict:
    text = queue_path.read_text(encoding="utf-8")
    lines, sections = parse_queue_file(text)
    entry = choose_candidate(sections, title=title)
    if entry is None:
        raise ValueError(f"queue entry not found for closeout: {title}")
    result = {
        "selected_section_before": entry["section"],
        "queue_transition": None,
        "queue_done_line": done_line,
        "already_done": entry["section"] == "Done" or entry.get("checked"),
    }
    if result["already_done"]:
        result["queue_transition"] = "Done -> Done"
        return result
    if write:
        updated = replace_entry_with_done_line(lines, sections, entry, done_line)
        queue_path.write_text(updated, encoding="utf-8")
    result["queue_transition"] = f"{entry['section']} -> Done"
    return result


def resolve_closeout_state_path(launcher_state_path: Path, explicit: str | None) -> Path | None:
    if explicit:
        return Path(explicit).resolve()
    stem = launcher_state_path.stem.replace("launcher-state", "closeout-state")
    if stem == launcher_state_path.stem:
        stem = f"{launcher_state_path.stem}-closeout"
    return launcher_state_path.with_name(f"{stem}.json")


def shlex_quote(text: str) -> str:
    return "'" + text.replace("'", "'\"'\"'") + "'"


def today_shanghai() -> str:
    return datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y-%m-%d")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--launcher-state", required=True, help="Path to subagent launcher state JSON")
    parser.add_argument("--session-log", help="Override child session log path")
    parser.add_argument("--result-text", help="Use explicit result text instead of scraping the child session log")
    parser.add_argument("--result-timestamp", help="Optional timestamp to pair with --result-text")
    parser.add_argument("--queue", help="Override queue path from launcher-state")
    parser.add_argument("--registry", help="Override subagent runtime registry path (default: ~/.openclaw/subagents/runs.json)")
    parser.add_argument("--closeout-state", help="Write a dedicated closeout-state JSON (default: derived from launcher-state)")
    parser.add_argument("--post-task-closeout-state", help="Optional dedicated state JSON for archive / commit closeout planning")
    parser.add_argument("--post-task-archive-dir", help="Override archive directory for post-task closeout")
    parser.add_argument("--commit-mode", choices=["none", "plan", "auto"], default="plan", help="Post-task git closeout mode (default: plan)")
    parser.add_argument("--date", help="Override done date (YYYY-MM-DD); defaults to Asia/Shanghai today")
    parser.add_argument("--announce-mode", choices=["auto", "chat-inject", "chat-send", "mock", "none"], default="auto", help="Visible broadcast mode for final done closeout (default: auto)")
    parser.add_argument("--deliver", action="store_true", help="Allow delivered closeout broadcast into the parent session (default: false in CLI, true under auto mode)")
    parser.add_argument("--timeout-ms", type=int, default=15000, help="chat.send timeoutMs for final done visible bridge")
    parser.add_argument("--write", action="store_true", help="Actually write queue / launcher-state / closeout-state")
    args = parser.parse_args()

    launcher_state_path = Path(args.launcher_state).resolve()
    launcher_state = load_json(str(launcher_state_path))

    agent_id = launcher_state.get("agent_id")
    child_session_id = launcher_state.get("child_session_id")
    child_session_key = launcher_state.get("child_session_key")
    title = launcher_state.get("selected_title") or (launcher_state.get("handoff_packet") or {}).get("title")
    queue_path = Path(args.queue or launcher_state.get("queue_path") or "tasks/QUEUE.md").resolve()

    if not agent_id:
        raise ValueError("launcher-state missing agent_id")
    if not child_session_id:
        raise ValueError("launcher-state missing child_session_id")
    if not title:
        raise ValueError("launcher-state missing selected_title")

    session_log_path = Path(args.session_log).resolve() if args.session_log else default_session_log(agent_id, child_session_id)
    child_result = build_child_result(args.result_text, timestamp=args.result_timestamp) if args.result_text else parse_child_session(session_log_path)

    done_date = args.date or today_shanghai()
    previous_closeout = launcher_state.get("closeout") or {}
    packet = launcher_state.get("handoff_packet") or {}

    if packet.get("verification_required") and not (packet.get("verified") in (True, 'true', 'True') and packet.get("delivered") in (True, 'true', 'True')):
        raise ValueError("verification_required=true but verified/delivered are not both true; do not close out as Done")

    done_line = previous_closeout.get("queue_done_line") or render_done_line(title, done_date, child_result.get("final_text", ""), note="subagent auto closeout")
    try:
        queue_result = closeout_queue(queue_path, title, done_line, write=args.write)
    except ValueError:
        if previous_closeout.get("closed_out"):
            queue_result = {"selected_section_before": "Done", "queue_transition": "Done -> Done", "queue_done_line": done_line, "already_done": True}
        else:
            raise

    closeout_state_path = resolve_closeout_state_path(launcher_state_path, args.closeout_state)
    recommended_command = f"python3 skills/orchestration-frontdoor/scripts/subagent_closeout_runner.py --launcher-state {shlex_quote(str(launcher_state_path))} --write"
    if closeout_state_path:
        recommended_command += f" --closeout-state {shlex_quote(str(closeout_state_path))}"
    if args.registry:
        recommended_command += f" --registry {shlex_quote(str(Path(args.registry).resolve()))}"

    owner = resolve_owner_contract(launcher_state)
    launcher_state["owner"] = owner

    result = {
        "ok": True,
        "closeout_version": CLOSEOUT_VERSION,
        "launcher_state_path": str(launcher_state_path),
        "owner": owner,
        "queue_path": str(queue_path),
        "selected_title": title,
        "child_session_key": child_session_key,
        "child_session_id": child_session_id,
        "child_session_log": str(session_log_path),
        "child_result": child_result,
        "queue": queue_result,
        "recommended_command": recommended_command,
    }

    closeout_payload = {
        "closeout_version": CLOSEOUT_VERSION,
        "closed_out": True,
        "closed_out_at": previous_closeout.get("closed_out_at") or datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(),
        "queue_path": str(queue_path),
        "queue_transition": previous_closeout.get("queue_transition") or queue_result.get("queue_transition"),
        "queue_done_line": previous_closeout.get("queue_done_line") or done_line,
        "child_session_log": str(session_log_path),
        "child_result_excerpt": child_result.get("final_excerpt"),
        "child_result_final_message_id": child_result.get("final_message_id"),
        "child_result_final_message_timestamp": child_result.get("final_message_timestamp"),
        "doc_url": child_result.get("doc_url"),
        "owner": owner,
        "owner_label": owner.get("label"),
        "owner_agent_id": owner.get("agent_id"),
        "owner_session_key": owner.get("session_key"),
        "owner_session_id": owner.get("session_id"),
        "closeout_state_path": str(closeout_state_path) if closeout_state_path else None,
        "plan_required": packet.get("plan_required"),
        "verification_required": packet.get("verification_required"),
        "acceptance_level": packet.get("acceptance_level"),
        "planned": packet.get("planned", True),
        "verified": True,
        "delivered": True,
    }
    launcher_state["closeout"] = closeout_payload

    refresh_task_ledger(launcher_state, launcher_state_path, write=bool(args.write))
    print(json.dumps({"ok": True, "closeout": closeout_payload, "queue": queue_result, "task_ledger": launcher_state.get("task_ledger")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
