#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

REPLY_CONTRACT_VERSION = "reply-contract-v2"
FEISHU_RE = re.compile(r"Feishu\[(?P<bot>[^\]]+)\]\s+(?P<chat_type>DM|Group)", re.S)

INTERNAL_RULES = [
    ("internal_cli", lambda text: "sender_id=cli" in text or "Sender: cli" in text),
    ("internal_runtime", lambda text: "OpenClaw runtime context (internal)" in text),
    ("internal_subagent_context", lambda text: "[Subagent Context]" in text or "[Subagent Task]:" in text),
    ("internal_exec", lambda text: text.startswith("System:") and "Exec completed" in text),
    ("internal_system", lambda text: text.startswith("System:") and "Feishu[" not in text),
]


@dataclass(slots=True)
class EventSource:
    kind: str
    channel: str
    external: bool
    preview: str
    chat_type: str | None = None
    bot: str | None = None
    sender_name: str | None = None
    sender_id: str | None = None
    message_id: str | None = None


@dataclass(slots=True)
class SessionEvent:
    id: str | None
    timestamp: str | None
    role: str
    text: str
    source: EventSource


@dataclass(slots=True)
class InternalEvent:
    kind: str
    session_event_id: str | None
    timestamp: str | None
    preview: str
    reason: str


@dataclass(slots=True)
class ExternalUser:
    channel: str
    sender_id: str
    sender_name: str | None
    chat_type: str | None
    account: str | None
    source_kind: str
    latest_message_id: str | None
    session_event_id: str | None


@dataclass(slots=True)
class ReplyTarget:
    kind: str
    reply_to_current: bool
    requires_external_relay: bool
    session_event_id: str | None
    external_message_id: str | None
    source_kind: str | None
    reason: str


@dataclass(slots=True)
class ChannelTarget:
    channel: str
    target_id: str
    reply_to_message_id: str | None
    account: str | None
    chat_type: str | None
    source_kind: str
    sender_name: str | None


@dataclass(slots=True)
class ReplyContract:
    status: str
    contract_version: str
    mode: str
    reply_to_current: bool
    requires_external_relay: bool
    current_event: dict[str, Any] | None
    latest_external_event: dict[str, Any] | None
    internal_event: dict[str, Any] | None
    external_user: dict[str, Any] | None
    reply_target: dict[str, Any]
    channel_target: dict[str, Any] | None
    instructions: list[str]
    agent_id: str
    session_id: str
    session_log_path: str
    user_event_count: int


def extract_text(message: dict[str, Any]) -> str:
    parts = []
    for part in (message.get("content") or []):
        if part.get("type") == "text":
            parts.append(part.get("text") or "")
    return "".join(parts).strip()


def first_group_match(text: str, patterns: list[str]) -> str | None:
    for pattern in patterns:
        match = re.search(pattern, text, re.S)
        if not match:
            continue
        for group in match.groups():
            if group:
                return group.strip()
    return None


def classify_user_text(text: str) -> EventSource:
    clean = (text or "").strip()
    feishu = FEISHU_RE.search(clean)
    if feishu:
        chat_type = (feishu.group("chat_type") or "DM").lower()
        kind = f"feishu_{chat_type}"
        sender_id = first_group_match(
            clean,
            [
                r"\(sender_id=([^)]+)\)",
                r'"sender_id"\s*:\s*"([^"]+)"',
                r"\|\s*([^\s]+)\s*\[msg:",
            ],
        )
        message_id = first_group_match(
            clean,
            [
                r"\[message_id=([^\]]+)\]",
                r"\[msg:([^\]]+)\]",
                r'"message_id"\s*:\s*"([^"]+)"',
            ],
        )
        sender_name = first_group_match(
            clean,
            [
                r"\sfrom\s+(.*?)\s+\(sender_id=",
                r'"sender"\s*:\s*"([^"]+)"',
                r'"name"\s*:\s*"([^"]+)"',
            ],
        ) or sender_id
        return EventSource(
            kind=kind,
            channel="feishu",
            external=True,
            preview=clean[:240],
            chat_type=chat_type,
            bot=feishu.group("bot"),
            sender_name=sender_name,
            sender_id=sender_id,
            message_id=message_id,
        )

    for kind, rule in INTERNAL_RULES:
        if rule(clean):
            return EventSource(
                kind=kind,
                channel="internal",
                external=False,
                preview=clean[:240],
            )

    return EventSource(
        kind="direct_user",
        channel="session",
        external=True,
        preview=clean[:240],
    )


def parse_session_entries(session_log_path: Path) -> list[SessionEvent]:
    entries: list[SessionEvent] = []
    for raw_line in session_log_path.read_text(encoding="utf-8").splitlines():
        if not raw_line.strip():
            continue
        obj = json.loads(raw_line)
        if obj.get("type") != "message":
            continue
        message = obj.get("message") or {}
        role = message.get("role")
        if role != "user":
            continue
        text = extract_text(message)
        if not text:
            continue
        entries.append(
            SessionEvent(
                id=obj.get("id"),
                timestamp=obj.get("timestamp"),
                role=role,
                text=text,
                source=classify_user_text(text),
            )
        )
    return entries


def event_to_dict(event: SessionEvent | None) -> dict[str, Any] | None:
    if event is None:
        return None
    return {
        "id": event.id,
        "timestamp": event.timestamp,
        "role": event.role,
        "text": event.text,
        "source": asdict(event.source),
    }


def build_internal_event(event: SessionEvent | None) -> InternalEvent | None:
    if not event or event.source.external:
        return None
    return InternalEvent(
        kind=event.source.kind,
        session_event_id=event.id,
        timestamp=event.timestamp,
        preview=event.source.preview,
        reason=f"current event is internal ({event.source.kind}) and must not be used as a user-facing reply target",
    )


def build_external_user(event: SessionEvent | None) -> ExternalUser | None:
    if not event or not event.source.external:
        return None
    if not event.source.sender_id:
        return None
    return ExternalUser(
        channel=event.source.channel,
        sender_id=event.source.sender_id,
        sender_name=event.source.sender_name,
        chat_type=event.source.chat_type,
        account=event.source.bot,
        source_kind=event.source.kind,
        latest_message_id=event.source.message_id,
        session_event_id=event.id,
    )


def build_channel_target(event: SessionEvent | None) -> ChannelTarget | None:
    if not event or not event.source.external:
        return None
    if event.source.channel == "feishu" and event.source.sender_id:
        return ChannelTarget(
            channel="feishu",
            target_id=event.source.sender_id,
            reply_to_message_id=event.source.message_id,
            account=event.source.bot,
            chat_type=event.source.chat_type,
            source_kind=event.source.kind,
            sender_name=event.source.sender_name,
        )
    return None


def validate_reply_contract(contract: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    mode = contract.get("mode")
    reply_target = contract.get("reply_target") or {}
    channel_target = contract.get("channel_target") or {}
    external_user = contract.get("external_user") or {}

    if contract.get("contract_version") != REPLY_CONTRACT_VERSION:
        errors.append(f"contract_version must be {REPLY_CONTRACT_VERSION}")
    if mode == "reply_to_current" and not contract.get("reply_to_current"):
        errors.append("reply_to_current mode must set reply_to_current=true")
    if mode == "relay_to_latest_external" and not contract.get("requires_external_relay"):
        errors.append("relay_to_latest_external mode must set requires_external_relay=true")
    if mode == "assistant_note_only" and reply_target.get("kind") != "assistant_note_only":
        errors.append("assistant_note_only mode must use assistant_note_only reply_target")
    if reply_target.get("kind") == "current_event" and not reply_target.get("reply_to_current"):
        errors.append("current_event reply_target must set reply_to_current=true")
    if reply_target.get("kind") == "latest_external_event" and not reply_target.get("requires_external_relay"):
        errors.append("latest_external_event reply_target must set requires_external_relay=true")
    if channel_target and external_user:
        if channel_target.get("channel") != external_user.get("channel"):
            errors.append("channel_target.channel must match external_user.channel")
        if channel_target.get("target_id") != external_user.get("sender_id"):
            errors.append("channel_target.target_id must match external_user.sender_id")
    if contract.get("requires_external_relay") and not contract.get("latest_external_event"):
        errors.append("requires_external_relay contract must keep latest_external_event")

    if errors:
        raise ValueError("invalid reply contract: " + "; ".join(errors))
    return contract


def build_empty_contract(*, agent_id: str, session_id: str, session_log_path: Path) -> dict[str, Any]:
    contract = ReplyContract(
        status="empty",
        contract_version=REPLY_CONTRACT_VERSION,
        mode="assistant_note_only",
        reply_to_current=False,
        requires_external_relay=False,
        current_event=None,
        latest_external_event=None,
        internal_event=None,
        external_user=None,
        reply_target=asdict(
            ReplyTarget(
                kind="assistant_note_only",
                reply_to_current=False,
                requires_external_relay=False,
                session_event_id=None,
                external_message_id=None,
                source_kind=None,
                reason="no user events found in transcript",
            )
        ),
        channel_target=None,
        instructions=["当前 session transcript 中没有用户消息，无法推断安全回复目标。"],
        agent_id=agent_id,
        session_id=session_id,
        session_log_path=str(session_log_path),
        user_event_count=0,
    )
    return validate_reply_contract(asdict(contract))


def build_reply_contract(entries: list[SessionEvent], *, agent_id: str, session_id: str, session_log_path: Path) -> dict[str, Any]:
    if not entries:
        return build_empty_contract(agent_id=agent_id, session_id=session_id, session_log_path=session_log_path)

    current = entries[-1]
    latest_external = next((candidate for candidate in reversed(entries) if candidate.source.external), None)
    current_external = current.source.external

    if current_external:
        instructions = [
            "当前事件本身就是外部用户消息，可直接按当前事件回复。",
            "只有在确实需要 thread/reply 语义时才使用 reply_to_current。",
        ]
        external_user = build_external_user(current)
        channel_target = build_channel_target(current)
        reply_target = ReplyTarget(
            kind="current_event",
            reply_to_current=True,
            requires_external_relay=False,
            session_event_id=current.id,
            external_message_id=current.source.message_id,
            source_kind=current.source.kind,
            reason="current user event is already the external reply target",
        )
        contract = ReplyContract(
            status="ok",
            contract_version=REPLY_CONTRACT_VERSION,
            mode="reply_to_current",
            reply_to_current=True,
            requires_external_relay=False,
            current_event=event_to_dict(current),
            latest_external_event=event_to_dict(latest_external),
            internal_event=None,
            external_user=asdict(external_user) if external_user else None,
            reply_target=asdict(reply_target),
            channel_target=asdict(channel_target) if channel_target else None,
            instructions=instructions,
            agent_id=agent_id,
            session_id=session_id,
            session_log_path=str(session_log_path),
            user_event_count=len(entries),
        )
        return validate_reply_contract(asdict(contract))

    relay_target = latest_external if latest_external and latest_external.id != current.id else None
    internal_event = build_internal_event(current)
    if relay_target:
        target_source = relay_target.source
        instructions = [
            f"当前事件属于内部来源（{current.source.kind or 'unknown'}），不要对当前事件使用 reply_to_current。",
            f"如需把内部进度/完成态真正回给用户，应转向最近一条外部消息（{target_source.kind or 'external'}）。",
        ]
        if target_source.channel == "feishu":
            instructions.append("Feishu 场景下，优先沿同一外部会话/消息上下文回给用户；不要把内部 cli/runtime 事件误当作回复目标。")
            instructions.append("除非用户明确要求‘以我自己的身份发送’，否则不要调用 feishu_im_user_message。")
        else:
            instructions.append("若当前渠道支持显式回复目标，优先绑定到 latest_external_event，而不是当前内部事件。")
        external_user = build_external_user(relay_target)
        channel_target = build_channel_target(relay_target)
        reply_target = ReplyTarget(
            kind="latest_external_event",
            reply_to_current=False,
            requires_external_relay=True,
            session_event_id=relay_target.id,
            external_message_id=relay_target.source.message_id,
            source_kind=relay_target.source.kind,
            reason="current event is internal, so reply must relay via the latest external user event",
        )
        contract = ReplyContract(
            status="ok",
            contract_version=REPLY_CONTRACT_VERSION,
            mode="relay_to_latest_external",
            reply_to_current=False,
            requires_external_relay=True,
            current_event=event_to_dict(current),
            latest_external_event=event_to_dict(relay_target),
            internal_event=asdict(internal_event) if internal_event else None,
            external_user=asdict(external_user) if external_user else None,
            reply_target=asdict(reply_target),
            channel_target=asdict(channel_target) if channel_target else None,
            instructions=instructions,
            agent_id=agent_id,
            session_id=session_id,
            session_log_path=str(session_log_path),
            user_event_count=len(entries),
        )
        return validate_reply_contract(asdict(contract))

    contract = ReplyContract(
        status="ok",
        contract_version=REPLY_CONTRACT_VERSION,
        mode="assistant_note_only",
        reply_to_current=False,
        requires_external_relay=False,
        current_event=event_to_dict(current),
        latest_external_event=event_to_dict(latest_external),
        internal_event=asdict(internal_event) if internal_event else None,
        external_user=None,
        reply_target=asdict(
            ReplyTarget(
                kind="assistant_note_only",
                reply_to_current=False,
                requires_external_relay=False,
                session_event_id=current.id,
                external_message_id=None,
                source_kind=current.source.kind,
                reason="current event is internal and no reusable external user target exists",
            )
        ),
        channel_target=None,
        instructions=[
            f"当前事件属于内部来源（{current.source.kind or 'unknown'}），且未找到可安全复用的外部用户目标。",
            "此时只应写 assistant note / transcript note，不应伪造 reply_to_current。",
        ],
        agent_id=agent_id,
        session_id=session_id,
        session_log_path=str(session_log_path),
        user_event_count=len(entries),
    )
    return validate_reply_contract(asdict(contract))


def infer_session_log_path(*, agent_id: str, session_id: str) -> Path:
    return Path.home() / ".openclaw" / "agents" / agent_id / "sessions" / f"{session_id}.jsonl"


def build_session_reply_contract(*, agent_id: str, session_id: str, session_log_path: str | None = None) -> dict[str, Any]:
    resolved_log = Path(session_log_path).resolve() if session_log_path else infer_session_log_path(agent_id=agent_id, session_id=session_id)
    entries = parse_session_entries(resolved_log)
    return build_reply_contract(entries, agent_id=agent_id, session_id=session_id, session_log_path=resolved_log)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent-id", required=True)
    parser.add_argument("--session-id", required=True)
    parser.add_argument("--session-log", help="Optional explicit transcript path")
    parser.add_argument("--write", help="Optional JSON file path to persist the reply contract")
    args = parser.parse_args()

    contract = build_session_reply_contract(
        agent_id=args.agent_id,
        session_id=args.session_id,
        session_log_path=args.session_log,
    )

    if args.write:
        out = Path(args.write).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(contract, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(contract, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
