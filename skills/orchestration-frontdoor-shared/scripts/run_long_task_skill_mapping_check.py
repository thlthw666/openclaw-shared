#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from install_workspace_adapter import ADAPTER_SKILL_NAMES, install_adapters
from run_skill_catalog_refresh import DEFAULT_WORKSPACES, infer_agent_id, load_sessions, touch_skill_md

REQUIRED_TRIGGER_PHRASES = [
    "调用长任务技能",
    "长任务技能",
]

OPTIONAL_TRIGGER_PHRASES = [
    "继续这个长任务",
    "继续推进长任务",
]


def discover_workspaces(raw: list[str] | None) -> list[Path]:
    if raw:
        return [Path(item).expanduser().resolve() for item in raw]
    return [path.resolve() for path in DEFAULT_WORKSPACES if path.exists()]


def session_visibility(agent_short: str, skill_name: str) -> dict[str, Any]:
    payload = load_sessions(agent_short)
    sessions = payload.get("sessions") or {}
    session_key = f"agent:{agent_short}-agent:main"
    entry = sessions.get(session_key)
    if not entry:
        return {"status": "no_main_session", "visible": False, "session_key": session_key}
    snapshot = entry.get("skillsSnapshot") or {}
    resolved = snapshot.get("resolvedSkills") or []
    names = [item.get("name") for item in resolved if isinstance(item, dict)]
    visible = skill_name in names
    return {
        "status": "visible" if visible else "stale_until_next_turn",
        "visible": visible,
        "session_key": session_key,
        "updated_at": entry.get("updatedAt"),
        "resolved_skill_count": len(resolved),
    }


def check_workspace(workspace_root: Path) -> dict[str, Any]:
    agent_short = infer_agent_id(workspace_root)
    adapters: dict[str, Any] = {}
    for skill_name in ADAPTER_SKILL_NAMES:
        adapter_root = workspace_root / "skills" / skill_name
        skill_md = adapter_root / "SKILL.md"
        text = skill_md.read_text(encoding="utf-8") if skill_md.exists() else ""
        required_hits = {phrase: phrase in text for phrase in REQUIRED_TRIGGER_PHRASES}
        optional_hits = {phrase: phrase in text for phrase in OPTIONAL_TRIGGER_PHRASES}
        adapters[skill_name] = {
            "adapter_root": str(adapter_root),
            "adapter_exists": adapter_root.exists(),
            "skill_md": str(skill_md),
            "skill_md_exists": skill_md.exists(),
            "required_trigger_hits": required_hits,
            "optional_trigger_hits": optional_hits,
            "required_trigger_ok": all(required_hits.values()),
            "session_visibility": session_visibility(agent_short, skill_name),
        }

    long_task_adapter = adapters.get("long-task-skill", {})
    frontdoor_adapter = adapters.get("orchestration-frontdoor", {})
    quasi_real_trigger_match = bool(
        long_task_adapter.get("adapter_exists")
        and long_task_adapter.get("skill_md_exists")
        and long_task_adapter.get("required_trigger_ok")
        and frontdoor_adapter.get("adapter_exists")
        and frontdoor_adapter.get("skill_md_exists")
        and frontdoor_adapter.get("required_trigger_ok")
    )
    return {
        "workspace_root": str(workspace_root),
        "agent_short": agent_short,
        "agent_id": f"{agent_short}-agent",
        "quasi_real_trigger_match": quasi_real_trigger_match,
        "adapters": adapters,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Verify long-task skill trigger/discoverability mapping across workspaces")
    parser.add_argument("workspace", nargs="*", help="Optional workspace roots (defaults to the six shared-agent workspaces)")
    parser.add_argument("--force-refresh", action="store_true", help="Reinstall both adapters in each workspace before checking")
    parser.add_argument("--touch-skill-md", action="store_true", help="Touch both adapter SKILL.md files before checking")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    workspaces = discover_workspaces(args.workspace)
    if not workspaces:
        raise SystemExit("no workspaces found")

    if args.force_refresh:
        for workspace_root in workspaces:
            install_adapters(workspace_root, force=True)
    if args.touch_skill_md:
        for workspace_root in workspaces:
            for skill_name in ADAPTER_SKILL_NAMES:
                touch_skill_md(workspace_root / "skills" / skill_name)

    items = [check_workspace(workspace_root) for workspace_root in workspaces]
    summary = {
        "workspace_count": len(items),
        "all_adapters_present": all(
            item["adapters"][skill_name]["adapter_exists"] and item["adapters"][skill_name]["skill_md_exists"]
            for item in items
            for skill_name in ADAPTER_SKILL_NAMES
        ),
        "all_trigger_phrases_present": all(
            item["adapters"][skill_name]["required_trigger_ok"]
            for item in items
            for skill_name in ADAPTER_SKILL_NAMES
        ),
        "quasi_real_trigger_match_count": sum(1 for item in items if item["quasi_real_trigger_match"]),
        "visible_counts": {
            skill_name: sum(1 for item in items if item["adapters"][skill_name]["session_visibility"]["visible"])
            for skill_name in ADAPTER_SKILL_NAMES
        },
        "stale_until_next_turn_counts": {
            skill_name: sum(1 for item in items if item["adapters"][skill_name]["session_visibility"]["status"] == "stale_until_next_turn")
            for skill_name in ADAPTER_SKILL_NAMES
        },
        "no_main_session_counts": {
            skill_name: sum(1 for item in items if item["adapters"][skill_name]["session_visibility"]["status"] == "no_main_session")
            for skill_name in ADAPTER_SKILL_NAMES
        },
    }

    print(json.dumps({"ok": True, "summary": summary, "workspaces": items}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
