#!/usr/bin/env python3
import argparse
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from queue_execution_bridge import parse_queue_file, strip_agent_prefix

DONE_AUTHORITY_VERSION = "subagent-done-authority-v1"
DEFAULT_REGISTRY_PATH = Path.home() / ".openclaw" / "subagents" / "runs.json"
SUBAGENTS_LIST_SOURCE = "openclaw-gateway-in-memory-subagentRuns"


def now_shanghai_iso() -> str:
    return datetime.now(ZoneInfo("Asia/Shanghai")).isoformat()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def resolve_title(launcher_state: dict):
    packet = launcher_state.get("handoff_packet") or {}
    return launcher_state.get("selected_title") or packet.get("title")


def resolve_queue_snapshot(launcher_state: dict, queue_path: str | None = None):
    resolved_path = Path(queue_path or launcher_state.get("queue_path") or "tasks/QUEUE.md").resolve()
    title = resolve_title(launcher_state)
    if not title:
        return {
            "path": str(resolved_path),
            "matched": False,
            "reason": "missing-title",
            "done": False,
        }
    if not resolved_path.exists():
        return {
            "path": str(resolved_path),
            "matched": False,
            "reason": "queue-missing",
            "done": False,
        }

    lines, sections = parse_queue_file(resolved_path.read_text(encoding="utf-8"))
    del lines
    summary_title = strip_agent_prefix(title)
    for section_name, payload in sections.items():
        for entry in payload.get("entries", []):
            entry_title = entry.get("title") or ""
            exact_match = entry_title == title
            done_line_match = section_name == "Done" and summary_title and summary_title in entry_title
            if not (exact_match or done_line_match):
                continue
            return {
                "path": str(resolved_path),
                "matched": True,
                "section": section_name,
                "done": bool(section_name == "Done" or entry.get("checked")),
                "checked": bool(entry.get("checked")),
                "match_kind": "exact" if exact_match else "done-line-summary",
                "block": entry.get("block"),
            }
    return {
        "path": str(resolved_path),
        "matched": False,
        "reason": "title-not-found",
        "done": False,
    }


def resolve_runtime_snapshot(runtime_consistency: dict | None):
    runtime = runtime_consistency or {}
    matched_run = runtime.get("matched_run") or {}
    runtime_result = (runtime.get("result") or "").strip()
    inactive = runtime.get("effective_runtime_active") is False or matched_run.get("ended_at") is not None
    reconciled = runtime_result in {"reconciled", "already-finished", "no-op"}
    return {
        "path": runtime.get("registry_path") or str(DEFAULT_REGISTRY_PATH),
        "result": runtime_result or None,
        "matched_run": matched_run,
        "inactive": inactive,
        "reconciled": reconciled,
        "done": inactive,
    }


def resolve_visible_snapshot(launcher_state: dict, closeout_broadcast: dict | None):
    visibility = launcher_state.get("visible_broadcast") or {}
    closeout = dict(visibility.get("closeout") or {})
    if closeout_broadcast:
        if closeout_broadcast.get("sent"):
            closeout["last_sent"] = True
        if closeout_broadcast.get("signature"):
            closeout["last_announced_signature"] = closeout_broadcast.get("signature")
    sent = bool(closeout.get("last_sent"))
    return {
        "sent": sent,
        "pending_replay": False,
        "last_announced_signature": closeout.get("last_announced_signature"),
        "message": closeout.get("last_message"),
    }


def build_done_authority(launcher_state: dict, *, runtime_consistency: dict | None = None, closeout_broadcast: dict | None = None, queue_path: str | None = None):
    closeout = launcher_state.get("closeout") or {}
    runtime = resolve_runtime_snapshot(runtime_consistency or launcher_state.get("runtime_consistency") or {})
    queue = resolve_queue_snapshot(launcher_state, queue_path=queue_path)
    visible = resolve_visible_snapshot(launcher_state, closeout_broadcast)

    closeout_closed_out = bool(closeout.get("closed_out"))
    execution_finished = bool(closeout.get("child_result_final_message_timestamp") or closeout.get("child_result_excerpt"))
    queue_done = bool(queue.get("done"))
    runtime_done = bool(runtime.get("done"))
    visible["pending_replay"] = closeout_closed_out and not visible["sent"]
    authoritative_done = closeout_closed_out and queue_done and runtime_done

    if authoritative_done and visible["sent"]:
        authoritative_state = "completed"
        stable_end_state = "closeout-visible + queue Done + runtime reconcile"
        summary = "后台链路已形成稳定结束态。"
        surface_note = "以本回执为准；即使 /subagents list 稍后才从 running 刷成 done，也无需再催。"
    elif authoritative_done:
        authoritative_state = "closed_out_pending_surface"
        stable_end_state = "closeout finished, awaiting visible replay"
        summary = "文件层已收口，但聊天展示层还需要一次回执补齐。"
        surface_note = "当前以 closeout 记录为准；heartbeat 会补发完成回执，无需重复催促。"
    elif closeout_closed_out and not queue_done:
        authoritative_state = "closeout_queue_drift"
        stable_end_state = "closeout finished, queue not yet Done"
        summary = "closeout 已发生，但 queue 还未对齐到 Done。"
        surface_note = "先以 closeout 记录排查 queue 漂移，再补回用户完成回执。"
    elif closeout_closed_out and not runtime_done:
        authoritative_state = "closeout_runtime_pending"
        stable_end_state = "closeout finished, runtime still active"
        summary = "closeout 已发生，但 runtime registry 还未对齐到结束态。"
        surface_note = "先 reconcile runtime registry，再把该任务视为稳定完成。"
    else:
        authoritative_state = "active"
        stable_end_state = "not-yet-complete"
        summary = "任务仍在进行中。"
        surface_note = "当前还未进入稳定结束态。"

    subagents_list_relation = "directly-aligned" if authoritative_done and visible["sent"] else "gateway-memory-eventual-view"
    result = {
        "ok": True,
        "done_authority_version": DONE_AUTHORITY_VERSION,
        "updated_at": now_shanghai_iso(),
        "authoritative_state": authoritative_state,
        "authoritative_done": authoritative_done,
        "stable_end_state": stable_end_state,
        "summary": summary,
        "surface_note": surface_note,
        "user_nudge_required": not (authoritative_done and (visible["sent"] or visible["pending_replay"])),
        "checks": {
            "execution_finished": execution_finished,
            "closeout_closed_out": closeout_closed_out,
            "queue_done": queue_done,
            "runtime_done": runtime_done,
            "runtime_reconciled": runtime.get("reconciled"),
            "visible_sent": visible["sent"],
            "visible_pending_replay": visible["pending_replay"],
        },
        "sources": {
            "closeout": {
                "closed_out": closeout_closed_out,
                "closed_out_at": closeout.get("closed_out_at"),
                "queue_transition": closeout.get("queue_transition"),
                "doc_url": closeout.get("doc_url"),
                "child_result_final_message_timestamp": closeout.get("child_result_final_message_timestamp"),
            },
            "queue": queue,
            "runtime": runtime,
            "visible": visible,
            "subagents_list": {
                "source": SUBAGENTS_LIST_SOURCE,
                "relation_to_runtime_registry": subagents_list_relation,
                "control_boundary": "external-gateway-memory",
                "authoritative_for_user_done": False,
                "note": "subagents list 读取网关内存态 subagentRuns；workspace closeout / runtime reconcile 写的是磁盘 registry 与可见回执，因此 child 真正退出前可能存在短暂时间差。",
            },
        },
    }

    launcher_state["done_authority"] = result
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--launcher-state", required=True)
    parser.add_argument("--queue", help="Optional queue path override")
    args = parser.parse_args()

    launcher_path = Path(args.launcher_state).resolve()
    launcher_state = load_json(launcher_path)
    result = build_done_authority(launcher_state, queue_path=args.queue)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
