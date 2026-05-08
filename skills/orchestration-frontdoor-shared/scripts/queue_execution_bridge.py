#!/usr/bin/env python3
import argparse
import json
import re
import sys
from pathlib import Path

SECTION_RE = re.compile(r"^##\s+(.*)$")
ENTRY_RE = re.compile(r"^\s*-\s*\[(?P<mark>[ xX])\]\s+(?P<title>.*)$")
META_RE = re.compile(r"^\s+-\s+([^:]+):\s*(.*)$")


def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text or "task"


def normalize_meta_key(key: str) -> str:
    return key.strip().lower().replace("-", "_").replace(" ", "_")


def truthy(value) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"true", "1", "yes", "y"}


def split_sections(lines):
    sections = {}
    current = None
    current_start = None
    for idx, line in enumerate(lines):
        m = SECTION_RE.match(line)
        if not m:
            continue
        section_name = m.group(1).strip()
        if current is not None:
            sections[current]["end"] = idx
        current = section_name
        current_start = idx
        sections[current] = {"start": current_start, "end": len(lines), "entries": []}
    return sections


def parse_queue_file(text: str):
    lines = text.splitlines()
    sections = split_sections(lines)
    section_names = list(sections.keys())

    for section_name in section_names:
        bounds = sections[section_name]
        idx = bounds["start"] + 1
        while idx < bounds["end"]:
            line = lines[idx]
            m = ENTRY_RE.match(line)
            if not m:
                idx += 1
                continue

            start = idx
            idx += 1
            while idx < bounds["end"]:
                if ENTRY_RE.match(lines[idx]) or SECTION_RE.match(lines[idx]):
                    break
                idx += 1
            end = idx
            block_lines = lines[start:end]
            meta = {}
            for meta_line in block_lines[1:]:
                mm = META_RE.match(meta_line)
                if not mm:
                    continue
                meta[normalize_meta_key(mm.group(1))] = mm.group(2).strip()

            sections[section_name]["entries"].append(
                {
                    "section": section_name,
                    "checked": m.group("mark").lower() == "x",
                    "title": m.group("title").strip(),
                    "start": start,
                    "end": end,
                    "block": "\n".join(block_lines),
                    "meta": meta,
                }
            )
    return lines, sections


def choose_candidate(sections, title=None):
    if title:
        for section_name in ["In Progress", "Ready", "Blocked", "Done"]:
            for entry in sections.get(section_name, {}).get("entries", []):
                if entry["title"] == title:
                    return entry
        return None

    for section_name in ["In Progress", "Ready"]:
        for entry in sections.get(section_name, {}).get("entries", []):
            if not entry["checked"]:
                return entry
    return None


def extract_agent_id_from_title(title: str):
    if not title or not title.startswith("@"):
        return None
    return title[1:].split(":", 1)[0].strip() or None


def extract_agent_id_from_session_key(session_key: str | None):
    if not session_key or not session_key.startswith("agent:"):
        return None
    parts = session_key.split(":")
    if len(parts) < 2:
        return None
    return parts[1].strip() or None


def build_owner_contract(meta: dict, execution_agent_id: str | None):
    raw_owner = {}
    nested_owner = meta.get("owner")
    if isinstance(nested_owner, dict):
        for key in ["label", "agent_id", "session_key", "session_id"]:
            value = nested_owner.get(key)
            if value not in (None, ""):
                raw_owner[key] = str(value)
    elif nested_owner not in (None, ""):
        raw_owner["label"] = str(nested_owner)

    raw_owner = {
        "label": meta.get("owner_label") or raw_owner.get("label"),
        "agent_id": meta.get("owner_agent") or meta.get("owner_agent_id") or raw_owner.get("agent_id"),
        "session_key": meta.get("owner_session_key") or raw_owner.get("session_key"),
        "session_id": meta.get("owner_session_id") or raw_owner.get("session_id"),
    }
    owner_agent_id = (
        raw_owner["agent_id"]
        or extract_agent_id_from_session_key(raw_owner["session_key"])
        or extract_agent_id_from_title(raw_owner["label"] or "")
        or execution_agent_id
    )
    owner = {
        "label": raw_owner["label"] or (f"@{owner_agent_id}" if owner_agent_id else None),
        "agent_id": owner_agent_id,
        "session_key": raw_owner["session_key"] or (f"agent:{owner_agent_id}:main" if owner_agent_id else None),
        "session_id": raw_owner["session_id"],
        "source": "queue_meta" if any(raw_owner.values()) else "execution_agent_fallback",
    }
    return {key: value for key, value in owner.items() if value not in (None, "")}


def build_handoff_packet(entry):
    meta = entry.get("meta", {})
    title = entry["title"]
    runtime = meta.get("runtime", "")
    agent_id = extract_agent_id_from_title(title)
    owner = build_owner_contract(meta, agent_id)
    packet = {
        "title": title,
        "runtime": runtime,
        "agent_id": agent_id,
        "owner": owner,
        "parent_session_key_hint": owner.get("session_key") or (f"agent:{agent_id}:main" if agent_id else None),
        "goal": meta.get("goal", ""),
        "done": meta.get("done", ""),
        "blocked": meta.get("blocked", ""),
        "reply": meta.get("reply", ""),
        "handoff": meta.get("handoff", ""),
        "checkpoint": meta.get("checkpoint", ""),
        "delivery_template": meta.get("delivery_template", ""),
        "return_to_main": meta.get("return_to_main", meta.get("return_to_main", "")),
        "plan_required": meta.get("plan_required", "false"),
        "verification_required": meta.get("verification_required", "false"),
        "acceptance_level": meta.get("acceptance_level", "execution"),
        "planned": meta.get("planned", "false"),
        "verified": meta.get("verified", "false"),
        "delivered": meta.get("delivered", "false"),
    }
    return packet


def decide_dispatch(entry):
    if entry is None:
        return {
            "dispatch_kind": "idle_no_dispatch",
            "can_start_here": False,
            "reason": "no actionable queue entry found",
        }

    section = entry["section"]
    meta = entry.get("meta", {})
    runtime = meta.get("runtime", "current-session").strip().lower()
    plan_required = truthy(meta.get("plan_required"))
    verification_required = truthy(meta.get("verification_required"))
    planned = truthy(meta.get("planned"))

    if section == "Blocked":
        return {
            "dispatch_kind": "blocked_no_dispatch",
            "can_start_here": False,
            "reason": "selected task is blocked",
        }
    if section == "Done" or entry["checked"]:
        return {
            "dispatch_kind": "done_no_dispatch",
            "can_start_here": False,
            "reason": "selected task is already done",
        }
    if plan_required and not planned:
        return {
            "dispatch_kind": "blocked_no_dispatch",
            "can_start_here": False,
            "reason": "plan_required=true but planned=false; do not start until plan is acknowledged",
        }
    if runtime == "cron":
        return {
            "dispatch_kind": "cron_no_dispatch",
            "can_start_here": False,
            "reason": "cron tasks are scheduled elsewhere; this bridge does not act as a scheduler",
        }
    if runtime == "subagent":
        return {
            "dispatch_kind": "subagent_handoff",
            "can_start_here": False,
            "reason": "subagent runtime needs a real launcher; current bridge only emits a handoff packet",
        }
    return {
        "dispatch_kind": "heartbeat_continue",
        "can_start_here": True,
        "reason": "current-session tasks can be claimed into SESSION-STATE and continued by heartbeat/current session",
        "verification_required": verification_required,
        "acceptance_level": meta.get("acceptance_level", "execution"),
    }


def move_entry(lines, sections, entry, target_section):
    start = entry["start"]
    end = entry["end"]
    block_lines = lines[start:end]
    reduced = lines[:start] + lines[end:]

    rebuilt_text = "\n".join(reduced).rstrip() + "\n"
    rebuilt_lines, rebuilt_sections = parse_queue_file(rebuilt_text)
    if target_section not in rebuilt_sections:
        raise ValueError(f"target section not found: {target_section}")

    insert_at = rebuilt_sections[target_section]["end"]
    new_lines = rebuilt_lines[:insert_at] + [""] + block_lines + [""] + rebuilt_lines[insert_at:]
    return "\n".join(new_lines).rstrip() + "\n"


def strip_agent_prefix(title: str) -> str:
    if title.startswith("@") and ":" in title:
        return title.split(":", 1)[1].strip()
    return title.strip()


def extract_first_url(text: str) -> str | None:
    match = re.search(r"https?://[^\s>]+", text or "")
    if not match:
        return None
    return match.group(0).rstrip(").,")


def render_done_line(title: str, done_date: str, child_result_text: str | None = None, note: str | None = None) -> str:
    summary = strip_agent_prefix(title)
    extras = []
    if note:
        extras.append(note)
    doc_url = extract_first_url(child_result_text or "")
    if doc_url:
        extras.append(f"doc={doc_url}")
    suffix = f"（{'；'.join(extras)}）" if extras else ""
    return f'- [x] {done_date}：完成“{summary}”{suffix}'


def replace_entry_with_done_line(lines, sections, entry, done_line: str):
    start = entry["start"]
    end = entry["end"]
    reduced = lines[:start] + lines[end:]
    rebuilt_text = "\n".join(reduced).rstrip() + "\n"
    rebuilt_lines, rebuilt_sections = parse_queue_file(rebuilt_text)
    if "Done" not in rebuilt_sections:
        raise ValueError("target section not found: Done")
    insert_at = rebuilt_sections["Done"]["end"]
    new_lines = rebuilt_lines[:insert_at] + [done_line, ""] + rebuilt_lines[insert_at:]
    return "\n".join(new_lines).rstrip() + "\n"


def render_session_state(entry, queue_path: str, dispatch_kind: str, queue_transition: str, bridge_state_path: str | None):
    meta = entry.get("meta", {})
    title = entry["title"]
    runtime = meta.get("runtime", "")
    return "\n".join(
        [
            "# SESSION-STATE.md",
            "",
            "## 当前任务",
            f"通过 queue bridge 接力：{title}",
            "",
            "## Bridge Dispatch",
            f"- Queue: `{queue_path}`",
            f"- Source Section: `{entry['section']}`",
            f"- Queue Transition: `{queue_transition}`",
            f"- Runtime: `{runtime}`",
            f"- Dispatch Kind: `{dispatch_kind}`",
            f"- Bridge State: `{bridge_state_path or 'not-written'}`",
            "",
            "## 当前目标",
            f"- {meta.get('goal', title)}",
            "",
            "## 当前断点",
            f"- {meta.get('handoff', '按 queue 条目继续推进')}",
            f"- {meta.get('checkpoint', '无额外检查点')}",
            "",
            "## Discipline State",
            f"- Plan Required: `{meta.get('plan_required', 'false')}`",
            f"- Verification Required: `{meta.get('verification_required', 'false')}`",
            f"- Acceptance Level: `{meta.get('acceptance_level', 'execution')}`",
            f"- Planned: `{meta.get('planned', 'false')}`",
            f"- Verified: `{meta.get('verified', 'false')}`",
            f"- Delivered: `{meta.get('delivered', 'false')}`",
            "",
            "## 完成定义",
            f"- {meta.get('done', '完成 queue 条目定义的交付')}",
            "",
            "## Return-to-main",
            f"- {meta.get('return_to_main', meta.get('reply', '回报当前阶段与关键结果'))}",
        ]
    ) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", default="tasks/QUEUE.md", help="Path to queue file")
    parser.add_argument("--title", help="Optional exact task title to dispatch")
    parser.add_argument("--start", choices=["heartbeat"], help="Actually start a directly supported dispatch path")
    parser.add_argument("--write", action="store_true", help="Allow file writes for start-mode side effects")
    parser.add_argument("--session-state", help="Path to write SESSION-STATE snapshot")
    parser.add_argument("--bridge-state", help="Path to write bridge-state JSON")
    args = parser.parse_args()

    queue_path = Path(args.queue).resolve()
    text = queue_path.read_text(encoding="utf-8")
    lines, sections = parse_queue_file(text)
    entry = choose_candidate(sections, title=args.title)
    decision = decide_dispatch(entry)

    handoff_packet = build_handoff_packet(entry) if entry else None
    result = {
        "ok": True,
        "bridge_version": "queue-execution-bridge-v2",
        "queue_path": str(queue_path),
        "selected_title": entry["title"] if entry else None,
        "selected_section": entry["section"] if entry else None,
        "runtime": entry.get("meta", {}).get("runtime") if entry else None,
        "dispatch_kind": decision["dispatch_kind"],
        "can_start_here": decision["can_start_here"],
        "reason": decision["reason"],
        "task": entry,
        "handoff_packet": handoff_packet,
        "effects": {
            "queue_updated": False,
            "session_state_written": False,
            "bridge_state_written": False,
            "queue_transition": None,
        },
    }

    if args.start:
        if args.start != "heartbeat":
            raise ValueError(f"unsupported start mode: {args.start}")
        if decision["dispatch_kind"] != "heartbeat_continue":
            raise ValueError(f"dispatch kind {decision['dispatch_kind']} cannot be started with --start heartbeat")
        if not args.write:
            raise ValueError("--start heartbeat requires --write")

        queue_transition = entry["section"]
        if entry["section"] == "Ready":
            updated_queue = move_entry(lines, sections, entry, "In Progress")
            queue_path.write_text(updated_queue, encoding="utf-8")
            queue_transition = "Ready -> In Progress"
            result["effects"]["queue_updated"] = True
        else:
            queue_transition = "In Progress -> In Progress"

        if args.session_state:
            session_state_path = Path(args.session_state).resolve()
            session_state_path.write_text(
                render_session_state(
                    entry,
                    queue_path=str(queue_path),
                    dispatch_kind=decision["dispatch_kind"],
                    queue_transition=queue_transition,
                    bridge_state_path=str(Path(args.bridge_state).resolve()) if args.bridge_state else None,
                ),
                encoding="utf-8",
            )
            result["effects"]["session_state_written"] = True

        if args.bridge_state:
            bridge_state_path = Path(args.bridge_state).resolve()
            bridge_state_path.parent.mkdir(parents=True, exist_ok=True)
            bridge_state_payload = {
                "bridge_version": result["bridge_version"],
                "dispatch_kind": result["dispatch_kind"],
                "queue_path": str(queue_path),
                "selected_title": result["selected_title"],
                "selected_section": "In Progress",
                "runtime": result["runtime"],
                "handoff_packet": handoff_packet,
                "queue_transition": queue_transition,
                "discipline": {
                    "plan_required": (entry.get("meta") or {}).get("plan_required"),
                    "verification_required": (entry.get("meta") or {}).get("verification_required"),
                    "acceptance_level": (entry.get("meta") or {}).get("acceptance_level"),
                    "planned": (entry.get("meta") or {}).get("planned"),
                    "verified": (entry.get("meta") or {}).get("verified"),
                    "delivered": (entry.get("meta") or {}).get("delivered"),
                },
            }
            bridge_state_path.write_text(json.dumps(bridge_state_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            result["effects"]["bridge_state_written"] = True

        result["selected_section"] = "In Progress"
        result["effects"]["queue_transition"] = queue_transition

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
