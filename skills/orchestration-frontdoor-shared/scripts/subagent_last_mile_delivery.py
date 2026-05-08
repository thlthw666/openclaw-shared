#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
from typing import Any


def _extract_last_json(stdout: str) -> dict[str, Any]:
    text = (stdout or "").strip()
    if not text:
        return {}
    for idx in range(len(text) - 1, -1, -1):
        if text[idx] != "{":
            continue
        candidate = text[idx:]
        try:
            parsed = json.loads(candidate)
        except Exception:
            continue
        if isinstance(parsed, dict):
            return parsed
    raise ValueError(f"unable to locate trailing JSON object in stdout: {text[:400]}")


def resolve_feishu_last_mile_target(reply_contract: dict | None) -> dict[str, Any] | None:
    contract = reply_contract or {}
    visible_plan = contract.get("visible_delivery_plan") or {}
    base_meta = {
        "reply_contract_version": contract.get("contract_version"),
        "delivery_plan_strategy": visible_plan.get("strategy") or "reply_contract_only",
        "owner_primary": bool(visible_plan.get("owner_primary")),
    }
    channel_target = contract.get("channel_target") or {}
    if channel_target.get("channel") == "feishu" and channel_target.get("target_id"):
        return {
            "channel": "feishu",
            "account": channel_target.get("account") or None,
            "target": channel_target.get("target_id"),
            "reply_to": channel_target.get("reply_to_message_id") or None,
            "chat_type": channel_target.get("chat_type") or None,
            "source_kind": channel_target.get("source_kind") or None,
            "sender_name": channel_target.get("sender_name") or channel_target.get("target_id"),
            **base_meta,
        }

    source = ((contract.get("latest_external_event") or {}).get("source") or {})
    if source.get("channel") != "feishu" or not source.get("sender_id"):
        return None
    return {
        "channel": "feishu",
        "account": source.get("bot") or None,
        "target": source.get("sender_id"),
        "reply_to": source.get("message_id") or None,
        "chat_type": source.get("chat_type") or None,
        "source_kind": source.get("kind") or None,
        "sender_name": source.get("sender_name") or source.get("sender_id"),
        **base_meta,
    }


def deliver_last_mile_message(message: str, *, reply_contract: dict | None, timeout_ms: int = 15000) -> dict[str, Any]:
    target = resolve_feishu_last_mile_target(reply_contract)
    visible_plan = (reply_contract or {}).get("visible_delivery_plan") or {}
    if not target:
        return {
            "ok": True,
            "sent": False,
            "reason": "no supported external target resolved from reply_contract",
            "reply_contract_mode": (reply_contract or {}).get("mode"),
            "reply_contract_version": (reply_contract or {}).get("contract_version"),
            "delivery_plan_strategy": visible_plan.get("strategy") or "reply_contract_only",
            "owner_primary": bool(visible_plan.get("owner_primary")),
        }

    cmd = [
        "openclaw",
        "message",
        "send",
        "--channel",
        target["channel"],
        "--target",
        target["target"],
        "--message",
        message,
        "--json",
    ]
    if target.get("account"):
        cmd.extend(["--account", str(target["account"])])
    if target.get("reply_to"):
        cmd.extend(["--reply-to", str(target["reply_to"])])

    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=max(int(timeout_ms / 1000) + 10, 20))
    if proc.returncode != 0:
        return {
            "ok": False,
            "sent": False,
            "transport": "openclaw-message-send",
            "target": target,
            "error": f"message send failed ({proc.returncode})",
            "stdout": (proc.stdout or "")[-2000:],
            "stderr": (proc.stderr or "")[-2000:],
        }

    payload = _extract_last_json(proc.stdout)
    result = {
        "ok": True,
        "sent": True,
        "transport": "openclaw-message-send",
        "target": target,
        "result": payload,
        "delivery_plan_strategy": target.get("delivery_plan_strategy"),
        "owner_primary": target.get("owner_primary"),
    }
    if isinstance(payload, dict):
        nested = payload.get("payload") if isinstance(payload.get("payload"), dict) else {}
        message_id = payload.get("messageId") or payload.get("message_id") or nested.get("messageId") or nested.get("message_id")
        chat_id = payload.get("chatId") or nested.get("chatId")
        if message_id:
            result["messageId"] = message_id
        if chat_id:
            result["chatId"] = chat_id
    return result
