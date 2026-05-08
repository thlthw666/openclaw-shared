#!/usr/bin/env python3
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from subagent_mixed_source_reply import REPLY_CONTRACT_VERSION, build_session_reply_contract


def write_session_log(path: Path, messages: list[str]):
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for idx, text in enumerate(messages, start=1):
        lines.append(
            json.dumps(
                {
                    "type": "message",
                    "id": f"m{idx}",
                    "timestamp": f"2026-03-23T02:3{idx}:00.000Z",
                    "message": {
                        "role": "user",
                        "content": [{"type": "text", "text": text}],
                    },
                },
                ensure_ascii=False,
            )
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    temp_root = Path(tempfile.mkdtemp(prefix="mixed-source-reply-smoke-"))
    session_log = temp_root / ".openclaw" / "agents" / "demo-agent" / "sessions" / "mixed.jsonl"

    write_session_log(
        session_log,
        [
            "System: [2026-03-23 09:46:01 GMT+8] Feishu[stock-analyst] DM from 张三 (sender_id=ou_test_user) [message_id=om_test_user_1]\n老板，继续推进这个长任务。",
            "System: [2026-03-23 09:47:10 GMT+8] Sender: cli (sender_id=cli)\n【进展同步】phase34 root cause confirmed",
        ],
    )

    contract = build_session_reply_contract(
        agent_id="demo-agent",
        session_id="mixed",
        session_log_path=str(session_log),
    )
    latest = contract.get("latest_external_event") or {}
    channel_target = contract.get("channel_target") or {}
    internal_event = contract.get("internal_event") or {}
    external_user = contract.get("external_user") or {}
    reply_target = contract.get("reply_target") or {}

    if contract.get("contract_version") != REPLY_CONTRACT_VERSION:
        raise RuntimeError(f"expected reply-contract-v2: {json.dumps(contract, ensure_ascii=False, indent=2)}")
    if contract.get("mode") != "relay_to_latest_external":
        raise RuntimeError(f"expected relay_to_latest_external: {json.dumps(contract, ensure_ascii=False, indent=2)}")
    if contract.get("reply_to_current"):
        raise RuntimeError(f"internal cli event must not reply_to_current: {json.dumps(contract, ensure_ascii=False, indent=2)}")
    if internal_event.get("kind") != "internal_cli":
        raise RuntimeError(f"expected typed internal_event.kind=internal_cli: {json.dumps(contract, ensure_ascii=False, indent=2)}")
    if reply_target.get("kind") != "latest_external_event" or not reply_target.get("requires_external_relay"):
        raise RuntimeError(f"expected latest_external_event reply_target: {json.dumps(contract, ensure_ascii=False, indent=2)}")
    if ((latest.get("source") or {}).get("channel")) != "feishu":
        raise RuntimeError(f"expected latest external channel=feishu: {json.dumps(contract, ensure_ascii=False, indent=2)}")
    if channel_target.get("target_id") != "ou_test_user" or channel_target.get("reply_to_message_id") != "om_test_user_1":
        raise RuntimeError(f"expected typed feishu channel_target: {json.dumps(contract, ensure_ascii=False, indent=2)}")
    if external_user.get("sender_id") != "ou_test_user":
        raise RuntimeError(f"expected typed external_user.sender_id: {json.dumps(contract, ensure_ascii=False, indent=2)}")

    direct_log = temp_root / ".openclaw" / "agents" / "demo-agent" / "sessions" / "direct.jsonl"
    write_session_log(
        direct_log,
        [
            "请继续总结，并完成后直接告诉我。",
        ],
    )
    direct_contract = build_session_reply_contract(
        agent_id="demo-agent",
        session_id="direct",
        session_log_path=str(direct_log),
    )
    direct_target = direct_contract.get("reply_target") or {}
    if direct_contract.get("mode") != "reply_to_current":
        raise RuntimeError(f"direct user message should be reply_to_current: {json.dumps(direct_contract, ensure_ascii=False, indent=2)}")
    if direct_target.get("kind") != "current_event" or not direct_target.get("reply_to_current"):
        raise RuntimeError(f"direct reply_target should point at current_event: {json.dumps(direct_contract, ensure_ascii=False, indent=2)}")

    print(
        json.dumps(
            {
                "ok": True,
                "reply_contract_version": contract.get("contract_version"),
                "mixed_mode": contract.get("mode"),
                "mixed_reply_target": reply_target.get("kind"),
                "mixed_channel_target": channel_target,
                "direct_mode": direct_contract.get("mode"),
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
