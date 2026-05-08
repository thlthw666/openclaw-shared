#!/usr/bin/env python3
import json
import re
import subprocess
import uuid
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from subagent_handoff_runner import resolve_parent_session
from subagent_last_mile_delivery import deliver_last_mile_message
from subagent_mixed_source_reply import build_session_reply_contract

VISIBLE_BRIDGE_VERSION = "subagent-visible-broadcast-v2"
URL_RE = re.compile(r"https?://[^\s>]+")
STRIP_LABEL_RE = re.compile(r"(?:飞书文档|文档链接|交付链接|doc_url|doc url)\s*[:：]\s*$", re.I)
DEFAULT_PROGRESS_REPLAY_AFTER_SECONDS = 900
DEFAULT_PROGRESS_REPLAY_STATUSES = {"in_progress"}


def now_shanghai_iso() -> str:
    return datetime.now(ZoneInfo("Asia/Shanghai")).isoformat()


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


def extract_agent_id_from_session_key(session_key: str | None):
    if not session_key or not session_key.startswith("agent:"):
        return None
    parts = session_key.split(":")
    if len(parts) < 2:
        return None
    return parts[1].strip() or None


def extract_agent_id_from_label(label: str | None):
    if not label or not label.startswith("@"):
        return None
    return label[1:].split(":", 1)[0].strip() or None


def resolve_owner_contract(launcher_state: dict):
    packet = launcher_state.get("handoff_packet") or {}
    raw_owner = launcher_state.get("owner") or packet.get("owner") or {}
    owner = {}
    if isinstance(raw_owner, dict):
        for key in ["label", "agent_id", "session_key", "session_id", "source"]:
            value = raw_owner.get(key)
            if value not in (None, ""):
                owner[key] = str(value)
    elif raw_owner not in (None, ""):
        owner["label"] = str(raw_owner)

    for source in (launcher_state, packet):
        for key, target in [
            ("owner", "label"),
            ("owner_label", "label"),
            ("owner_agent", "agent_id"),
            ("owner_agent_id", "agent_id"),
            ("owner_session_key", "session_key"),
            ("owner_session_id", "session_id"),
        ]:
            value = source.get(key)
            if value in (None, ""):
                continue
            if key == "owner" and isinstance(value, dict):
                continue
            owner[target] = str(value)

    owner_agent_id = (
        owner.get("agent_id")
        or extract_agent_id_from_session_key(owner.get("session_key"))
        or extract_agent_id_from_session_key(launcher_state.get("parent_session_key"))
        or extract_agent_id_from_label(owner.get("label"))
        or launcher_state.get("agent_id")
        or packet.get("agent_id")
    )
    owner["agent_id"] = owner_agent_id
    owner["session_key"] = owner.get("session_key") or launcher_state.get("parent_session_key") or packet.get("parent_session_key_hint") or (f"agent:{owner_agent_id}:main" if owner_agent_id else None)
    owner["session_id"] = owner.get("session_id") or launcher_state.get("parent_session_id")
    owner["label"] = owner.get("label") or (f"@{owner_agent_id}" if owner_agent_id else None)
    owner["source"] = owner.get("source") or ("launcher-state" if (launcher_state.get("owner") or packet.get("owner")) else "execution-agent-fallback")
    return {key: value for key, value in owner.items() if value not in (None, "")}


def owner_display(owner: dict | None):
    owner = owner or {}
    return owner.get("label") or owner.get("agent_id") or owner.get("session_key")


def has_explicit_owner(owner: dict | None):
    owner = owner or {}
    return bool(owner) and owner.get("source") != "execution-agent-fallback"


def build_visible_delivery_plan(*, owner: dict | None, target: dict | None = None, reply_contract: dict | None = None):
    owner = owner or {}
    target = target or {}
    reply_contract = reply_contract or {}
    owner_primary = has_explicit_owner(owner)
    fallback_reply_target = reply_contract.get("reply_target") or {}
    plan = {
        "strategy": "owner_primary_with_reply_contract_fallback" if owner_primary else "reply_contract_only",
        "owner_primary": owner_primary,
        "owner": owner if owner_primary else None,
        "session_note_target": {
            "session_key": target.get("key"),
            "session_id": target.get("sessionId"),
            "source": target.get("source"),
        },
        "fallback_reply_target": {
            "kind": fallback_reply_target.get("kind"),
            "session_event_id": fallback_reply_target.get("session_event_id"),
            "external_message_id": fallback_reply_target.get("external_message_id"),
            "source_kind": fallback_reply_target.get("source_kind"),
            "requires_external_relay": fallback_reply_target.get("requires_external_relay"),
        },
        "reply_contract_mode": reply_contract.get("mode"),
        "requires_external_relay": bool(reply_contract.get("requires_external_relay")),
    }
    if not owner_primary:
        plan.pop("owner", None)
    return plan


def attach_owner_delivery_metadata(contract: dict | None, *, owner: dict | None, target: dict | None, agent_id: str | None):
    enriched = dict(contract or {})
    if agent_id:
        enriched.setdefault("owner_agent_id", agent_id)
    if has_explicit_owner(owner):
        enriched.setdefault("owner_label", owner_display(owner))
    enriched["visible_delivery_plan"] = build_visible_delivery_plan(
        owner=owner,
        target=target,
        reply_contract=enriched,
    )
    return enriched


def resolve_parent_target(launcher_state: dict):
    packet = launcher_state.get("handoff_packet") or {}
    owner = resolve_owner_contract(launcher_state)
    parent_session_key = launcher_state.get("parent_session_key") or owner.get("session_key") or packet.get("parent_session_key_hint")
    parent_session_id = launcher_state.get("parent_session_id") or owner.get("session_id")
    if parent_session_key and parent_session_id:
        return {
            "key": parent_session_key,
            "sessionId": parent_session_id,
            "source": "launcher-state",
        }
    agent_id = owner.get("agent_id") or launcher_state.get("agent_id") or packet.get("agent_id")
    if not agent_id:
        raise ValueError("launcher-state missing agent_id / parent session hint")
    session = resolve_parent_session(
        agent_id=agent_id,
        parent_session_key=parent_session_key,
        parent_session_id=parent_session_id,
    )
    session = dict(session)
    session["source"] = "resolved"
    return session


def send_session_message(session_key: str, message: str, *, deliver: bool, timeout_ms: int):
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


def inject_session_note(session_key: str, message: str, *, timeout_ms: int):
    return run_json(
        [
            "openclaw",
            "gateway",
            "call",
            "chat.inject",
            "--json",
            "--params",
            json.dumps({"sessionKey": session_key, "message": message}, ensure_ascii=False),
            "--timeout",
            str(timeout_ms + 5000),
        ]
    )


def resolve_reply_contract(target: dict, launcher_state: dict):
    session_id = target.get("sessionId") or launcher_state.get("parent_session_id")
    owner = resolve_owner_contract(launcher_state)
    agent_id = owner.get("agent_id") or launcher_state.get("agent_id") or ((launcher_state.get("handoff_packet") or {}).get("agent_id"))
    if not session_id or not agent_id:
        return attach_owner_delivery_metadata(
            {
                "status": "unavailable",
                "mode": "assistant_note_only",
                "reply_to_current": False,
                "requires_external_relay": False,
                "instructions": ["launcher-state 缺少 session_id 或 owner/agent_id，无法计算 mixed-source reply contract。"],
            },
            owner=owner,
            target=target,
            agent_id=agent_id,
        )
    try:
        contract = build_session_reply_contract(agent_id=agent_id, session_id=session_id)
        return attach_owner_delivery_metadata(
            contract,
            owner=owner,
            target=target,
            agent_id=agent_id,
        )
    except Exception as exc:
        return attach_owner_delivery_metadata(
            {
                "status": "error",
                "mode": "assistant_note_only",
                "reply_to_current": False,
                "requires_external_relay": False,
                "error": str(exc),
                "instructions": ["mixed-source reply contract 计算失败，已回退到 assistant note-only。"],
            },
            owner=owner,
            target=target,
            agent_id=agent_id,
        )


def choose_announce_mode(mode: str, reply_contract: dict | None = None):
    if mode != "auto":
        return mode
    return "chat-inject"


def maybe_deliver_last_mile(message: str, *, reply_contract: dict | None, deliver: bool, timeout_ms: int):
    if not deliver:
        return {
            "ok": True,
            "sent": False,
            "reason": "deliver disabled; skip external last-mile delivery",
        }
    return deliver_last_mile_message(message, reply_contract=reply_contract, timeout_ms=timeout_ms)


def attach_external_delivery(send_result: dict, *, external_delivery: dict | None):
    if not external_delivery:
        return send_result
    merged = {**send_result, "external_delivery": external_delivery}
    if external_delivery.get("sent"):
        scope = merged.get("delivery_scope")
        if scope == "session_note_only":
            merged["delivery_scope"] = "session_note_plus_external_last_mile"
        elif not scope:
            merged["delivery_scope"] = "external_last_mile"
    return merged


def normalize_status(value: str | None) -> str:
    return re.sub(r"[\s-]+", "_", (value or "").strip().lower()) or "unknown"


def parse_iso_datetime(value: str | None):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value))
    except Exception:
        return None


def resolve_progress_replay_policy(progress_payload: dict | None):
    payload = progress_payload or {}
    policy = dict(payload.get("intra_milestone_broadcast") or {})
    statuses = [normalize_status(item) for item in (policy.get("allowed_statuses") or DEFAULT_PROGRESS_REPLAY_STATUSES)]
    statuses = [item for item in statuses if item and item != "unknown"]
    stale_after_seconds = policy.get("stale_after_seconds")
    try:
        stale_after_seconds = int(stale_after_seconds) if stale_after_seconds is not None else DEFAULT_PROGRESS_REPLAY_AFTER_SECONDS
    except Exception:
        stale_after_seconds = DEFAULT_PROGRESS_REPLAY_AFTER_SECONDS
    return {
        "policy_version": policy.get("policy_version") or "subagent-intra-milestone-progress-v1",
        "enabled": bool(policy.get("enabled", True)),
        "replay_via": policy.get("replay_via") or "heartbeat_bridge",
        "stale_after_seconds": max(stale_after_seconds, 0),
        "allowed_statuses": statuses or sorted(DEFAULT_PROGRESS_REPLAY_STATUSES),
        "history_mutation": policy.get("history_mutation") or "none",
    }


def progress_replay_due(progress_payload: dict, category: dict, *, replay_policy: dict):
    if not replay_policy.get("enabled"):
        return False, "replay policy disabled", 0
    stale_after_seconds = int(replay_policy.get("stale_after_seconds") or 0)
    if stale_after_seconds <= 0:
        return False, "replay stale window disabled", 0
    current_status = normalize_status(progress_payload.get("current_status"))
    allowed_statuses = set(replay_policy.get("allowed_statuses") or [])
    if allowed_statuses and current_status not in allowed_statuses:
        return False, f"status {current_status} not eligible for replay", 0
    last_announced_at = parse_iso_datetime(category.get("last_announced_at") or category.get("last_attempted_at"))
    if last_announced_at is None:
        return True, "no previous visible progress timestamp; replay allowed", stale_after_seconds
    now = parse_iso_datetime(now_shanghai_iso())
    elapsed_seconds = max(int((now - last_announced_at).total_seconds()), 0)
    if elapsed_seconds < stale_after_seconds:
        return False, f"replay cooldown active ({elapsed_seconds}s < {stale_after_seconds}s)", elapsed_seconds
    return True, f"stale heartbeat window reached ({elapsed_seconds}s >= {stale_after_seconds}s)", elapsed_seconds


def ensure_visibility_state(launcher_state: dict):
    payload = dict(launcher_state.get("visible_broadcast") or {})
    payload["broadcast_version"] = VISIBLE_BRIDGE_VERSION
    launcher_state["visible_broadcast"] = payload
    return payload


def persist_attempt(category_state: dict, *, signature: str, mode: str, message: str, sent: bool, send_result=None, error: str | None = None, extra: dict | None = None):
    category_state["last_signature"] = signature
    category_state["last_attempted_at"] = now_shanghai_iso()
    category_state["last_mode"] = mode
    category_state["last_message"] = message
    category_state["last_sent"] = bool(sent)
    category_state["last_send_result"] = send_result
    category_state["last_error"] = error
    if extra:
        category_state.update(extra)


def normalize_excerpt(text: str, *, limit: int = 220):
    if not text:
        return ""
    compact = str(text)
    compact = URL_RE.sub("", compact)
    compact = re.sub(r"<\s*>", " ", compact)
    compact = STRIP_LABEL_RE.sub("", compact)
    compact = re.sub(r"\n+", " ", compact)
    compact = re.sub(r"\s+", " ", compact).strip(" -\n\t：:")
    compact = re.sub(r"(?:飞书摘要|文档链接|交付链接|飞书文档)\s*[:：]\s*$", "", compact, flags=re.I).strip(" -\n\t：:")
    if len(compact) <= limit:
        return compact
    return compact[: limit - 1].rstrip(" -：:") + "…"


def format_progress_message(title: str, progress_payload: dict, *, pending_count: int, delivery: dict | None = None, replay_mode: str | None = None, replay_policy: dict | None = None, owner: dict | None = None):
    latest = progress_payload.get("latest_event") or {}
    lines = [f"【进展同步】{title}"]
    if has_explicit_owner(owner):
        lines.append(f"- 前台 Owner：{owner_display(owner)}")
        lines.append("- 播报策略：Owner first（优先沿触发代理前台会话播报，必要时再做安全 relay）")
    if replay_mode:
        stale_after_seconds = int((replay_policy or {}).get("stale_after_seconds") or 0)
        if replay_mode == "heartbeat_stale":
            hint = f"（静默阈值 {stale_after_seconds}s）" if stale_after_seconds else ""
            lines.append(f"- 当前仍停留在同一里程碑；heartbeat 正在继续同步阶段进展，避免长时间静默{hint}")
        else:
            lines.append(f"- 同一里程碑持续播报已触发：{replay_mode}")
    elif pending_count > 1:
        lines.append(f"- 本轮摘要：检测到 {pending_count} 条未播报更新，现合并转发最新阶段")
    lines.extend(
        [
            f"- 当前阶段：{latest.get('milestone') or progress_payload.get('current_milestone') or 'unknown'}",
            f"- 阶段状态：{latest.get('status') or progress_payload.get('current_status') or 'unknown'}",
        ]
    )
    note = (latest.get("note") or progress_payload.get("current_note") or "").strip()
    if note:
        label = "- 当前焦点：" if replay_mode else "- 本轮产出："
        lines.append(f"{label}{note}")
    if (delivery or {}).get("report_like"):
        lines.append("- 最终交付：默认优先写入飞书云文档，并先回 doc_url")
    lines.append("- 下一步：继续推进下一里程碑，完成后自动回执")
    return "\n".join(lines)


def format_supervisor_message(title: str, payload: dict):
    decision = payload.get("decision")
    progress = payload.get("progress") or {}
    resumed = payload.get("resumed") or {}
    lines = [f"【后台续跑】{title}"]
    if decision == "resume":
        lines.append("- heartbeat 已检测到 orphaned In Progress，并触发自动接力")
    elif decision == "blocked":
        lines.append("- heartbeat 检查到当前任务需要人工关注，暂未自动续跑")
    else:
        lines.append(f"- heartbeat decision：{decision}")
    milestone = progress.get("current_milestone")
    if milestone:
        lines.append(f"- 当前里程碑：{milestone}")
    reason = payload.get("reason")
    if reason:
        lines.append(f"- 原因：{reason}")
    if decision == "resume":
        child_key = resumed.get("child_session_key")
        if child_key:
            lines.append(f"- 新 child：{child_key}")
        elif resumed:
            lines.append("- 新 child：已请求重接，等待可见")
    return "\n".join(lines)


def format_closeout_message(title: str, closeout_payload: dict, child_result: dict | None = None, delivery: dict | None = None, owner: dict | None = None):
    child_result = child_result or {}
    transition = closeout_payload.get("queue_transition") or "Done"
    doc_url = child_result.get("doc_url") or closeout_payload.get("doc_url")
    lines = [f"【结果已交付】{title}", f"- 完成状态：已自动收口（{transition}）"]
    if has_explicit_owner(owner):
        lines.append(f"- 前台 Owner：{owner_display(owner)}")
    if doc_url:
        lines.append(f"- 交付链接：{doc_url}")
    elif (delivery or {}).get("report_like"):
        lines.append("- 交付链接：当前任务默认应优先回飞书 doc_url，如缺失请回查交付链路")
    excerpt = normalize_excerpt(child_result.get("final_excerpt") or closeout_payload.get("child_result_excerpt") or "")
    if excerpt:
        lines.append(f"- 核心结果：{excerpt}")
    surface_note = (closeout_payload.get("surface_note") or "").strip()
    if surface_note:
        lines.append(f"- 稳定结束态：{surface_note}")
    lines.append("- 后续动作：如 heartbeat 发现展示层漏发，会自动补回执")
    return "\n".join(lines)


def announce_progress(launcher_state: dict, progress_payload: dict, *, mode: str = "auto", deliver: bool = True, timeout_ms: int = 15000, force: bool = False, allow_repeat: bool = False, repeat_mode: str = "heartbeat_stale"):
    visibility = ensure_visibility_state(launcher_state)
    category = dict(visibility.get("progress") or {})
    latest = progress_payload.get("latest_event") or {}
    event_index = int(latest.get("event_index") or 0)
    last_announced = int(category.get("last_announced_event_index") or 0)
    replay_policy = resolve_progress_replay_policy(progress_payload)
    replay_due = False
    replay_reason = None
    replay_elapsed_seconds = 0

    if mode == "none":
        visibility["progress"] = category
        return {"ok": True, "sent": False, "reason": "announce-mode none"}
    if event_index <= 0:
        visibility["progress"] = category
        return {"ok": True, "sent": False, "reason": "no progress event available"}
    if not force and event_index <= last_announced:
        if allow_repeat:
            replay_due, replay_reason, replay_elapsed_seconds = progress_replay_due(progress_payload, category, replay_policy=replay_policy)
        if not replay_due:
            visibility["progress"] = category
            return {
                "ok": True,
                "sent": False,
                "reason": replay_reason or "progress event already announced",
                "event_index": event_index,
                "replay_policy": replay_policy,
            }

    pending_count = 0 if replay_due else max(int(progress_payload.get("history_count") or event_index) - last_announced, 1)
    title = launcher_state.get("selected_title") or ((launcher_state.get("handoff_packet") or {}).get("title")) or "subagent task"
    owner = resolve_owner_contract(launcher_state)
    message = format_progress_message(
        title,
        progress_payload,
        pending_count=pending_count,
        delivery=launcher_state.get("delivery") or ((launcher_state.get("handoff_packet") or {}).get("delivery")),
        replay_mode=repeat_mode if replay_due else None,
        replay_policy=replay_policy,
        owner=owner,
    )
    signature = (
        f"progress-replay:{event_index}:{repeat_mode}:{now_shanghai_iso()}"
        if replay_due
        else f"progress:{event_index}:{latest.get('updated_at') or ''}"
    )

    try:
        actual_mode = choose_announce_mode(mode)
        if actual_mode == "mock":
            packet = launcher_state.get("handoff_packet") or {}
            target = {
                "key": launcher_state.get("parent_session_key") or packet.get("parent_session_key_hint"),
                "sessionId": launcher_state.get("parent_session_id"),
                "source": "mock-hint",
            }
            reply_contract = resolve_reply_contract(target, launcher_state)
            send_result = {
                "status": "mocked",
                "deliver": bool(deliver),
                "sessionKey": target.get("key"),
                "message": message,
                "reply_contract": reply_contract,
            }
        else:
            target = resolve_parent_target(launcher_state)
            reply_contract = resolve_reply_contract(target, launcher_state)
            actual_mode = choose_announce_mode(mode, reply_contract)
            if actual_mode == "chat-inject":
                send_result = inject_session_note(target["key"], message, timeout_ms=timeout_ms)
                send_result = {
                    **send_result,
                    "delivery_scope": "session_note_only",
                    "reply_contract": reply_contract,
                }
            elif actual_mode == "chat-send":
                send_result = send_session_message(target["key"], message, deliver=deliver, timeout_ms=timeout_ms)
                send_result = {
                    **send_result,
                    "reply_contract": reply_contract,
                }
            else:
                raise ValueError(f"unsupported announce mode: {mode}")
        external_delivery = maybe_deliver_last_mile(message, reply_contract=reply_contract, deliver=deliver, timeout_ms=timeout_ms)
        send_result = attach_external_delivery(send_result, external_delivery=external_delivery)
        category.update(
            {
                "last_announced_event_index": event_index,
                "last_announced_at": now_shanghai_iso(),
                "last_pending_count": pending_count,
                "last_reply_mode": (reply_contract or {}).get("mode"),
                "last_owner_delivery_plan": (reply_contract or {}).get("visible_delivery_plan"),
                "last_replay_mode": repeat_mode if replay_due else None,
                "last_replay_reason": replay_reason if replay_due else None,
                "last_replay_elapsed_seconds": replay_elapsed_seconds if replay_due else 0,
                "last_replay_policy": replay_policy if replay_due else category.get("last_replay_policy"),
            }
        )
        persist_attempt(
            category,
            signature=signature,
            mode=actual_mode,
            message=message,
            sent=True,
            send_result=send_result,
        )
        visibility["progress"] = category
        return {
            "ok": True,
            "sent": True,
            "mode": actual_mode,
            "signature": signature,
            "event_index": event_index,
            "pending_count": pending_count,
            "message": message,
            "reply_contract": reply_contract,
            "send_result": send_result,
            "replayed": replay_due,
            "replay_mode": repeat_mode if replay_due else None,
            "replay_reason": replay_reason,
            "replay_policy": replay_policy,
        }
    except Exception as exc:
        persist_attempt(
            category,
            signature=signature,
            mode=locals().get("actual_mode", choose_announce_mode(mode)),
            message=message,
            sent=False,
            error=str(exc),
            extra={
                "last_pending_count": pending_count,
                "last_replay_mode": repeat_mode if replay_due else None,
                "last_replay_reason": replay_reason if replay_due else None,
                "last_replay_elapsed_seconds": replay_elapsed_seconds if replay_due else 0,
            },
        )
        visibility["progress"] = category
        return {
            "ok": False,
            "sent": False,
            "mode": locals().get("actual_mode", choose_announce_mode(mode)),
            "signature": signature,
            "event_index": event_index,
            "pending_count": pending_count,
            "message": message,
            "error": str(exc),
            "replayed": replay_due,
            "replay_mode": repeat_mode if replay_due else None,
            "replay_reason": replay_reason,
            "replay_policy": replay_policy,
        }


def announce_supervisor(launcher_state: dict, supervisor_payload: dict, *, mode: str = "auto", deliver: bool = True, timeout_ms: int = 15000, force: bool = False):
    visibility = ensure_visibility_state(launcher_state)
    category = dict(visibility.get("supervisor") or {})
    decision = supervisor_payload.get("decision")
    if mode == "none":
        visibility["supervisor"] = category
        return {"ok": True, "sent": False, "reason": "announce-mode none"}
    if decision not in {"resume", "blocked"}:
        visibility["supervisor"] = category
        return {"ok": True, "sent": False, "reason": f"decision {decision} does not require visible broadcast"}

    progress = supervisor_payload.get("progress") or {}
    resumed = supervisor_payload.get("resumed") or {}
    signature = "|".join(
        [
            decision or "unknown",
            supervisor_payload.get("reason") or "",
            progress.get("current_milestone") or "",
            resumed.get("child_session_key") or resumed.get("child_session_id") or "",
        ]
    )
    if not force and signature == (category.get("last_signature") or ""):
        visibility["supervisor"] = category
        return {"ok": True, "sent": False, "reason": "supervisor decision already announced", "signature": signature}

    title = supervisor_payload.get("selected_title") or launcher_state.get("selected_title") or ((launcher_state.get("handoff_packet") or {}).get("title")) or "subagent task"
    message = format_supervisor_message(title, supervisor_payload)

    try:
        actual_mode = choose_announce_mode(mode)
        if actual_mode == "mock":
            packet = launcher_state.get("handoff_packet") or {}
            target = {
                "key": launcher_state.get("parent_session_key") or packet.get("parent_session_key_hint"),
                "sessionId": launcher_state.get("parent_session_id"),
                "source": "mock-hint",
            }
            reply_contract = resolve_reply_contract(target, launcher_state)
            send_result = {
                "status": "mocked",
                "deliver": bool(deliver),
                "sessionKey": target.get("key"),
                "message": message,
                "reply_contract": reply_contract,
            }
        else:
            target = resolve_parent_target(launcher_state)
            reply_contract = resolve_reply_contract(target, launcher_state)
            actual_mode = choose_announce_mode(mode, reply_contract)
            if actual_mode == "chat-inject":
                send_result = inject_session_note(target["key"], message, timeout_ms=timeout_ms)
                send_result = {
                    **send_result,
                    "delivery_scope": "session_note_only",
                    "reply_contract": reply_contract,
                }
            elif actual_mode == "chat-send":
                send_result = send_session_message(target["key"], message, deliver=deliver, timeout_ms=timeout_ms)
                send_result = {
                    **send_result,
                    "reply_contract": reply_contract,
                }
            else:
                raise ValueError(f"unsupported announce mode: {mode}")
        external_delivery = maybe_deliver_last_mile(message, reply_contract=reply_contract, deliver=deliver, timeout_ms=timeout_ms)
        send_result = attach_external_delivery(send_result, external_delivery=external_delivery)
        persist_attempt(
            category,
            signature=signature,
            mode=actual_mode,
            message=message,
            sent=True,
            send_result=send_result,
            extra={"last_reply_mode": (reply_contract or {}).get("mode")},
        )
        category["last_announced_at"] = now_shanghai_iso()
        visibility["supervisor"] = category
        return {
            "ok": True,
            "sent": True,
            "mode": actual_mode,
            "signature": signature,
            "message": message,
            "reply_contract": reply_contract,
            "send_result": send_result,
        }
    except Exception as exc:
        persist_attempt(
            category,
            signature=signature,
            mode=locals().get("actual_mode", choose_announce_mode(mode)),
            message=message,
            sent=False,
            error=str(exc),
        )
        visibility["supervisor"] = category
        return {
            "ok": False,
            "sent": False,
            "mode": locals().get("actual_mode", choose_announce_mode(mode)),
            "signature": signature,
            "message": message,
            "error": str(exc),
        }


def announce_closeout(launcher_state: dict, closeout_payload: dict, *, child_result: dict | None = None, mode: str = "auto", deliver: bool = True, timeout_ms: int = 15000, force: bool = False):
    visibility = ensure_visibility_state(launcher_state)
    category = dict(visibility.get("closeout") or {})
    closed_out = bool(closeout_payload.get("closed_out"))
    if mode == "none":
        visibility["closeout"] = category
        return {"ok": True, "sent": False, "reason": "announce-mode none"}
    if not closed_out:
        visibility["closeout"] = category
        return {"ok": True, "sent": False, "reason": "closeout not marked complete"}

    signature = "|".join(
        [
            closeout_payload.get("closed_out_at") or "",
            closeout_payload.get("queue_transition") or "",
            closeout_payload.get("doc_url") or (child_result or {}).get("doc_url") or "",
            closeout_payload.get("child_result_excerpt") or (child_result or {}).get("final_excerpt") or "",
        ]
    )
    if not force and signature and signature == (category.get("last_announced_signature") or ""):
        visibility["closeout"] = category
        return {"ok": True, "sent": False, "reason": "closeout already announced", "signature": signature}

    title = launcher_state.get("selected_title") or ((launcher_state.get("handoff_packet") or {}).get("title")) or "subagent task"
    owner = closeout_payload.get("owner") or resolve_owner_contract(launcher_state)
    message = format_closeout_message(
        title,
        closeout_payload,
        child_result=child_result,
        delivery=launcher_state.get("delivery") or ((launcher_state.get("handoff_packet") or {}).get("delivery")),
        owner=owner,
    )

    try:
        actual_mode = choose_announce_mode(mode)
        if actual_mode == "mock":
            packet = launcher_state.get("handoff_packet") or {}
            target = {
                "key": launcher_state.get("parent_session_key") or packet.get("parent_session_key_hint"),
                "sessionId": launcher_state.get("parent_session_id"),
                "source": "mock-hint",
            }
            reply_contract = resolve_reply_contract(target, launcher_state)
            send_result = {
                "status": "mocked",
                "deliver": bool(deliver),
                "sessionKey": target.get("key"),
                "message": message,
                "reply_contract": reply_contract,
            }
        else:
            target = resolve_parent_target(launcher_state)
            reply_contract = resolve_reply_contract(target, launcher_state)
            actual_mode = choose_announce_mode(mode, reply_contract)
            if actual_mode == "chat-inject":
                send_result = inject_session_note(target["key"], message, timeout_ms=timeout_ms)
                send_result = {
                    **send_result,
                    "delivery_scope": "session_note_only",
                    "reply_contract": reply_contract,
                }
            elif actual_mode == "chat-send":
                send_result = send_session_message(target["key"], message, deliver=deliver, timeout_ms=timeout_ms)
                send_result = {
                    **send_result,
                    "reply_contract": reply_contract,
                }
            else:
                raise ValueError(f"unsupported announce mode: {mode}")
        external_delivery = maybe_deliver_last_mile(message, reply_contract=reply_contract, deliver=deliver, timeout_ms=timeout_ms)
        send_result = attach_external_delivery(send_result, external_delivery=external_delivery)
        persist_attempt(
            category,
            signature=f"closeout:{signature}",
            mode=actual_mode,
            message=message,
            sent=True,
            send_result=send_result,
            extra={
                "last_announced_signature": signature,
                "last_announced_closed_out_at": closeout_payload.get("closed_out_at"),
                "last_reply_mode": (reply_contract or {}).get("mode"),
            },
        )
        category["last_announced_at"] = now_shanghai_iso()
        visibility["closeout"] = category
        return {
            "ok": True,
            "sent": True,
            "mode": actual_mode,
            "signature": signature,
            "message": message,
            "reply_contract": reply_contract,
            "send_result": send_result,
        }
    except Exception as exc:
        persist_attempt(
            category,
            signature=f"closeout:{signature}",
            mode=locals().get("actual_mode", choose_announce_mode(mode)),
            message=message,
            sent=False,
            error=str(exc),
            extra={"last_announced_signature": category.get("last_announced_signature")},
        )
        visibility["closeout"] = category
        return {
            "ok": False,
            "sent": False,
            "mode": locals().get("actual_mode", choose_announce_mode(mode)),
            "signature": signature,
            "message": message,
            "error": str(exc),
        }
