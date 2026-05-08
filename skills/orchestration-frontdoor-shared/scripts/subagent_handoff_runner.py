#!/usr/bin/env python3
import argparse
import json
import subprocess
import sys
import time
import uuid
from pathlib import Path

from queue_execution_bridge import (
    build_handoff_packet,
    choose_candidate,
    decide_dispatch,
    move_entry,
    parse_queue_file,
    slugify,
)
from subagent_delivery_plan import build_delivery_contract
from subagent_task_ledger import refresh_task_ledger


LAUNCHER_VERSION = "subagent-handoff-runner-v1"


def parse_json_stdout(stdout: str):
    text = stdout.strip()
    if not text:
        return {}
    return json.loads(text)


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return parse_json_stdout(proc.stdout)


def extract_agent_id_from_title(title: str | None):
    if not title:
        return None
    if not title.startswith("@"):
        return None
    agent_part = title[1:].split(":", 1)[0].strip()
    return agent_part or None


def extract_agent_id_from_session_key(session_key: str | None):
    if not session_key or not session_key.startswith("agent:"):
        return None
    parts = session_key.split(":")
    if len(parts) < 2:
        return None
    return parts[1].strip() or None


def normalize_owner_contract(packet: dict, execution_agent_id: str, *, parent_session_key: str | None = None, parent_session_id: str | None = None):
    raw_owner = packet.get("owner") or {}
    owner = {}
    if isinstance(raw_owner, dict):
        for key in ["label", "agent_id", "session_key", "session_id", "source"]:
            value = raw_owner.get(key)
            if value not in (None, ""):
                owner[key] = str(value)
    elif raw_owner not in (None, ""):
        owner["label"] = str(raw_owner)

    for key, target in [
        ("owner", "label"),
        ("owner_label", "label"),
        ("owner_agent", "agent_id"),
        ("owner_agent_id", "agent_id"),
        ("owner_session_key", "session_key"),
        ("owner_session_id", "session_id"),
    ]:
        value = packet.get(key)
        if value in (None, ""):
            continue
        if key == "owner" and isinstance(value, dict):
            continue
        owner[target] = str(value)

    explicit_owner = bool(owner)
    resolved_session_key = parent_session_key or owner.get("session_key") or packet.get("parent_session_key_hint")
    owner_agent_id = (
        owner.get("agent_id")
        or extract_agent_id_from_session_key(resolved_session_key)
        or extract_agent_id_from_title(owner.get("label"))
        or execution_agent_id
    )
    owner["agent_id"] = owner_agent_id
    owner["session_key"] = resolved_session_key or (f"agent:{owner_agent_id}:main" if owner_agent_id else None)
    owner["session_id"] = parent_session_id or owner.get("session_id")
    owner["label"] = owner.get("label") or (f"@{owner_agent_id}" if owner_agent_id else None)
    owner["source"] = owner.get("source") or (
        "cli-parent-session" if (parent_session_key or parent_session_id) else "packet-owner" if explicit_owner else "execution-agent-fallback"
    )
    return {key: value for key, value in owner.items() if value not in (None, "")}


def enrich_packet(packet: dict):
    title = packet.get("title")
    agent_id = packet.get("agent_id") or extract_agent_id_from_title(title)
    if agent_id:
        packet["agent_id"] = agent_id
        packet.setdefault("parent_session_key_hint", f"agent:{agent_id}:main")
    return packet


def load_packet_from_file(path_str: str):
    data = json.loads(Path(path_str).read_text(encoding="utf-8"))
    if isinstance(data, dict) and "handoff_packet" in data:
        data = data["handoff_packet"]
    if not isinstance(data, dict):
        raise ValueError("handoff packet file must contain a JSON object")
    return enrich_packet(data), None, None, None, None


def load_packet_from_queue(queue_path: str, title: str | None):
    resolved = Path(queue_path).resolve()
    text = resolved.read_text(encoding="utf-8")
    lines, sections = parse_queue_file(text)
    entry = choose_candidate(sections, title=title)
    if entry is None:
        raise ValueError("no matching queue entry found")
    decision = decide_dispatch(entry)
    if decision["dispatch_kind"] != "subagent_handoff":
        raise ValueError(
            f"selected queue entry is not subagent_handoff: {decision['dispatch_kind']} ({decision['reason']})"
        )
    packet = enrich_packet(build_handoff_packet(entry))
    return packet, resolved, lines, sections, entry


def list_sessions(agent_id: str):
    data = run_json(["openclaw", "sessions", "--agent", agent_id, "--json"])
    return data.get("sessions", [])


def resolve_parent_session(agent_id: str, parent_session_key: str | None, parent_session_id: str | None):
    sessions = list_sessions(agent_id)
    resolved_key = parent_session_key or f"agent:{agent_id}:main"
    if parent_session_id:
        for session in sessions:
            if session.get("sessionId") == parent_session_id:
                return session
        return {
            "key": resolved_key,
            "sessionId": parent_session_id,
            "kind": None,
        }
    for session in sessions:
        if session.get("key") == resolved_key:
            return session
    raise ValueError(f"parent session not found for key: {resolved_key}")


def build_spawn_message(agent_id: str, task_text: str):
    return f"/subagents spawn {agent_id} {task_text}"


def send_spawn_message(session_key: str, message: str, deliver: bool, timeout_ms: int):
    params = {
        "sessionKey": session_key,
        "message": message,
        "deliver": bool(deliver),
        "timeoutMs": timeout_ms,
        "idempotencyKey": str(uuid.uuid4()),
    }
    return run_json(
        [
            "openclaw",
            "gateway",
            "call",
            "chat.send",
            "--json",
            "--params",
            json.dumps(params, ensure_ascii=False),
            "--timeout",
            str(timeout_ms + 5000),
        ]
    )


def wait_for_child_session(agent_id: str, before_keys: set[str], timeout_seconds: int):
    deadline = time.time() + max(timeout_seconds, 0)
    latest_sessions = []
    while True:
        latest_sessions = list_sessions(agent_id)
        for session in latest_sessions:
            key = session.get("key", "")
            if ":subagent:" in key and key not in before_keys:
                return session, latest_sessions
        if time.time() >= deadline:
            return None, latest_sessions
        time.sleep(1)


def write_session_state(path_str: str, *, title: str, queue_path: str | None, queue_transition: str | None, parent_session_key: str, child_session_key: str | None, run_id: str | None, packet: dict, task_ledger_summary: dict | None = None):
    owner = packet.get("owner") or {}
    owner_identity = owner.get("label") or owner.get("agent_id") or owner.get("session_key")
    lines = [
        "# SESSION-STATE.md",
        "",
        "## 当前任务",
        f"通过 explicit subagent launcher 接力：{title}",
        "",
        "## Launcher Dispatch",
        f"- Queue: `{queue_path or 'packet-only'}`",
        f"- Queue Transition: `{queue_transition or 'none'}`",
        f"- Runtime: `{packet.get('runtime', '')}`",
        f"- Agent: `{packet.get('agent_id', 'unknown')}`",
        f"- Front Owner: `{owner_identity or 'none'}`",
        f"- Parent Session: `{parent_session_key}`",
        f"- Child Session: `{child_session_key or 'not-yet-visible'}`",
        f"- Run Id: `{run_id or 'unknown'}`",
    ]

    progress = packet.get("progress") or {}
    closeout = packet.get("closeout") or {}
    if progress:
        lines.extend(
            [
                f"- Progress State: `{progress.get('progress_state_path')}`",
                f"- Progress Runner: `{progress.get('runner_command_template')}`",
            ]
        )
    if closeout:
        lines.extend(
            [
                f"- Launcher State: `{closeout.get('launcher_state_path')}`",
                f"- Closeout State: `{closeout.get('closeout_state_path')}`",
            ]
        )
    if task_ledger_summary:
        lines.extend(
            [
                f"- Task Ledger: `{task_ledger_summary.get('task_ledger_path')}`",
                f"- Ledger Lifecycle: `{task_ledger_summary.get('lifecycle_state') or 'unknown'}`",
            ]
        )

    delivery_template = packet.get("delivery_template")
    if delivery_template:
        lines.extend(
            [
                f"- Delivery Template: `{delivery_template}`",
            ]
        )

    delivery = packet.get("delivery") or {}
    if delivery.get("report_like"):
        lines.extend(
            [
                f"- Default Delivery: `{delivery.get('delivery_kind')}`",
                f"- Delivery Runner: `{delivery.get('runner_command_template')}`",
            ]
        )

    lines.extend(
        [
            "",
            "## 当前目标",
            f"- {packet.get('goal') or title}",
            "",
            "## 当前断点",
            f"- {packet.get('handoff') or '已把 handoff packet 送入显式 launcher'}",
            f"- {packet.get('checkpoint') or '等待子会话继续推进 / 回传'}",
        ]
    )

    if progress:
        lines.extend(
            [
                f"- 里程碑切换时执行 progress：`{progress.get('runner_command_template')}`",
            ]
        )

    if closeout:
        lines.extend(
            [
                f"- 完成后先执行 closeout：`{closeout.get('runner_command')}`",
            ]
        )

    lines.extend(
        [
            "",
            "## 完成定义",
            f"- {packet.get('done') or '完成 queue 条目定义的交付'}",
            "",
            "## Return-to-main",
            f"- {packet.get('return_to_main') or packet.get('reply') or '回报当前阶段与关键结果'}",
        ]
    )
    Path(path_str).resolve().write_text("\n".join(lines) + "\n", encoding="utf-8")


def default_launcher_state_path(queue_path: Path | None, title: str | None):
    if queue_path is None or not title:
        return None
    return queue_path.parent / f"subagent-launcher-state-{slugify(title)}.json"


def derive_progress_contract(launcher_state_path: Path | None, session_state_path: str | None):
    if launcher_state_path is None:
        return None
    stem = launcher_state_path.stem.replace("launcher-state", "progress-state")
    if stem == launcher_state_path.stem:
        stem = f"{launcher_state_path.stem}-progress"
    progress_state_path = launcher_state_path.with_name(f"{stem}.json")
    command = (
        f"python3 skills/orchestration-frontdoor/scripts/subagent_progress_runner.py "
        f"--launcher-state '{launcher_state_path}' --milestone '<milestone>' --status in_progress --note '<note>' "
        f"--write --progress-state '{progress_state_path}'"
    )
    if session_state_path:
        command += f" --session-state '{session_state_path}'"
    return {
        "progress_version": "subagent-progress-runner-v1",
        "progress_state_path": str(progress_state_path),
        "session_state_path": session_state_path,
        "runner_command_template": command,
        "intra_milestone_broadcast": {
            "policy_version": "subagent-intra-milestone-progress-v1",
            "enabled": True,
            "replay_via": "heartbeat_bridge",
            "stale_after_seconds": 900,
            "allowed_statuses": ["in_progress"],
            "history_mutation": "none",
        },
    }


def derive_closeout_contract(launcher_state_path: Path | None, session_state_path: str | None):
    if launcher_state_path is None:
        return None
    stem = launcher_state_path.stem.replace("launcher-state", "closeout-state")
    if stem == launcher_state_path.stem:
        stem = f"{launcher_state_path.stem}-closeout"
    closeout_state_path = launcher_state_path.with_name(f"{stem}.json")
    command = (
        f"python3 skills/orchestration-frontdoor/scripts/subagent_closeout_runner.py "
        f"--launcher-state '{launcher_state_path}' --write --closeout-state '{closeout_state_path}'"
    )
    return {
        "launcher_state_path": str(launcher_state_path),
        "closeout_state_path": str(closeout_state_path),
        "session_state_path": session_state_path,
        "runner_command": command,
    }


def derive_delivery_contract(launcher_state_path: Path | None, packet: dict):
    if launcher_state_path is None:
        return None
    return build_delivery_contract(
        title=packet.get("title"),
        goal=packet.get("goal"),
        launcher_state_path=str(launcher_state_path),
    )


def append_delivery_instructions(packet: dict, delivery: dict | None):
    if not delivery or not delivery.get("report_like"):
        return packet
    packet = dict(packet)
    packet["delivery"] = delivery
    task_text = packet.get("task_text", "").rstrip()
    delivery_block = (
        "\n\n默认交付：\n"
        "- 该任务命中 report-doc-first；若结果是报告 / 盘点 / 复盘 / 长文，请优先写入飞书云文档并先回 doc_url\n"
        f"- 可调用交付 runner：{delivery['runner_command_template']}\n"
        "- 若已生成 doc_url，回主会话时先给链接，再补一句 1-3 行结果摘要\n"
    )
    packet["task_text"] = task_text + delivery_block
    return packet


def append_progress_instructions(packet: dict, progress: dict | None):
    if not progress:
        return packet
    packet = dict(packet)
    packet["progress"] = progress
    task_text = packet.get("task_text", "").rstrip()
    replay = progress.get("intra_milestone_broadcast") or {}
    replay_note = ""
    if replay.get("enabled"):
        replay_note = f"- 若长时间停留在同一 milestone，heartbeat bridge 会在静默超过 {replay.get('stale_after_seconds')}s 后继续同步当前阶段（不追加新 history）\n"
    progress_block = (
        "\n\n里程碑播报：\n"
        f"- 每次阶段切换时，立刻执行：{progress['runner_command_template']}\n"
        "- 让 launcher-state.progress / progress-state / SESSION-STATE 明确反映当前里程碑\n"
        + replay_note
        + "- progress 只负责播报阶段状态，不替代最终 closeout\n"
    )
    packet["task_text"] = task_text + progress_block
    return packet


def append_closeout_instructions(packet: dict, closeout: dict | None):
    if not closeout:
        return packet
    packet = dict(packet)
    packet["closeout"] = closeout
    task_text = packet.get("task_text", "").rstrip()
    closeout_block = (
        "\n\n自动收口：\n"
        f"- 当完成定义满足时，先执行：{closeout['runner_command']}\n"
        "- 让 queue 从 In Progress 自动收口到 Done，并把 child 最终结果写回 closeout state\n"
        "- 收口命令完成后，再回主会话汇报最终结果\n"
    )
    packet["task_text"] = task_text + closeout_block
    return packet


def main():
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--packet", help="Path to a handoff packet JSON file")
    source.add_argument("--queue", help="Path to queue file; selects a subagent task via bridge semantics")
    parser.add_argument("--title", help="Exact queue title when using --queue")
    parser.add_argument("--agent-id", help="Override agent id; otherwise derive from packet title")
    parser.add_argument("--parent-session-key", help="Parent session key to send the spawn command into")
    parser.add_argument("--parent-session-id", help="Explicit parent session id (optional)")
    parser.add_argument("--launch", action="store_true", help="Actually send the spawn message via chat.send")
    parser.add_argument("--deliver", action="store_true", help="Allow delivered chat.send (default false / internal only)")
    parser.add_argument("--write", action="store_true", help="Allow queue/session-state/launcher-state writes")
    parser.add_argument("--session-state", help="Write SESSION-STATE.md snapshot after launch")
    parser.add_argument("--launcher-state", help="Write launcher state JSON after launch/dry-run")
    parser.add_argument("--timeout-ms", type=int, default=15000, help="chat.send timeoutMs")
    parser.add_argument("--wait-seconds", type=int, default=15, help="Seconds to wait for a visible child session")
    args = parser.parse_args()

    if args.queue:
        packet, queue_path, lines, sections, entry = load_packet_from_queue(args.queue, args.title)
    else:
        packet, queue_path, lines, sections, entry = load_packet_from_file(args.packet)

    agent_id = args.agent_id or packet.get("agent_id")
    if not agent_id:
        raise ValueError("unable to determine agent id; pass --agent-id explicitly")
    packet["agent_id"] = agent_id
    owner = normalize_owner_contract(
        packet,
        agent_id,
        parent_session_key=args.parent_session_key,
        parent_session_id=args.parent_session_id,
    )
    packet["owner"] = owner
    packet["parent_session_key_hint"] = owner.get("session_key") or packet.get("parent_session_key_hint") or f"agent:{agent_id}:main"

    launcher_state_path = None
    if args.write:
        launcher_state_path = Path(args.launcher_state).resolve() if args.launcher_state else default_launcher_state_path(queue_path, packet.get("title"))
    progress = derive_progress_contract(launcher_state_path, args.session_state) if launcher_state_path else None
    closeout = derive_closeout_contract(launcher_state_path, args.session_state) if launcher_state_path else None
    delivery = derive_delivery_contract(launcher_state_path, packet) if launcher_state_path else None
    packet = append_delivery_instructions(packet, delivery)
    packet = append_progress_instructions(packet, progress)
    packet = append_closeout_instructions(packet, closeout)

    parent_session = resolve_parent_session(
        agent_id=owner.get("agent_id") or agent_id,
        parent_session_key=owner.get("session_key") or packet.get("parent_session_key_hint"),
        parent_session_id=owner.get("session_id"),
    )
    parent_session_key = parent_session.get("key")
    parent_session_id = parent_session.get("sessionId")
    if parent_session_key:
        owner["session_key"] = parent_session_key
        packet["parent_session_key_hint"] = parent_session_key
    if parent_session_id:
        owner["session_id"] = parent_session_id
    packet["owner"] = owner
    spawn_message = build_spawn_message(agent_id, packet.get("task_text", ""))

    before_sessions = list_sessions(agent_id)
    before_subagent_keys = {s.get("key") for s in before_sessions if ":subagent:" in s.get("key", "")}

    result = {
        "ok": True,
        "launcher_version": LAUNCHER_VERSION,
        "source": "queue" if args.queue else "packet",
        "selected_title": packet.get("title"),
        "queue_path": str(queue_path) if queue_path else None,
        "runtime": packet.get("runtime"),
        "agent_id": agent_id,
        "owner": owner,
        "parent_session_key": parent_session_key,
        "parent_session_id": parent_session_id,
        "launch_method": "chat.send",
        "launch_requested": bool(args.launch),
        "deliver": bool(args.deliver),
        "handoff_packet": packet,
        "launcher_state_path": str(launcher_state_path) if launcher_state_path else None,
        "delivery": delivery,
        "progress": progress,
        "closeout": closeout,
        "spawn_message_preview": spawn_message,
        "send_result": None,
        "child_session_key": None,
        "child_session_id": None,
        "child_visible": False,
        "effects": {
            "queue_updated": False,
            "queue_transition": None,
            "session_state_written": False,
            "launcher_state_written": False,
        },
    }

    if args.launch:
        send_result = send_spawn_message(
            session_key=parent_session_key,
            message=spawn_message,
            deliver=args.deliver,
            timeout_ms=args.timeout_ms,
        )
        result["send_result"] = send_result
        child_session, _latest_sessions = wait_for_child_session(agent_id, before_subagent_keys, args.wait_seconds)
        if child_session:
            result["child_session_key"] = child_session.get("key")
            result["child_session_id"] = child_session.get("sessionId")
            result["child_visible"] = True

    queue_transition = None
    if args.write and queue_path and entry:
        queue_transition = f"{entry['section']} -> {entry['section']}"
        if entry["section"] == "Ready":
            updated_queue = move_entry(lines, sections, entry, "In Progress")
            queue_path.write_text(updated_queue, encoding="utf-8")
            queue_transition = "Ready -> In Progress"
            result["effects"]["queue_updated"] = True
        elif entry["section"] == "In Progress":
            queue_transition = "In Progress -> In Progress"
        result["effects"]["queue_transition"] = queue_transition

    if args.write and launcher_state_path:
        refresh_task_ledger(result, launcher_state_path, write=False)

    if args.write and args.session_state:
        write_session_state(
            args.session_state,
            title=packet.get("title") or "subagent handoff",
            queue_path=str(queue_path) if queue_path else None,
            queue_transition=queue_transition,
            parent_session_key=parent_session_key,
            child_session_key=result.get("child_session_key"),
            run_id=(result.get("send_result") or {}).get("runId"),
            packet=packet,
            task_ledger_summary=result.get("task_ledger"),
        )
        result["effects"]["session_state_written"] = True

    if args.write and launcher_state_path:
        launcher_state_path.parent.mkdir(parents=True, exist_ok=True)
        result["effects"]["launcher_state_written"] = True
        refresh_task_ledger(result, launcher_state_path, write=True)
        launcher_state_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
