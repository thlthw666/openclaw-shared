#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from install_workspace_adapter import (
    ADAPTER_SKILL_NAMES,
    PRIMARY_ADAPTER_SKILL_NAME,
    install_adapters,
)

REFRESH_CONTRACT_VERSION = "skill-catalog-refresh-contract-v1"

DEFAULT_WORKSPACES = [
    Path("/root/.openclaw/workspace-general-agent"),
    Path("/root/.openclaw/workspace-cognitive-agent"),
    Path("/root/.openclaw/workspace-stock-analyst-agent"),
    Path("/root/.openclaw/workspace-tech-explorer-agent"),
    Path("/root/.openclaw/workspace-trend-agent"),
    Path("/root/.openclaw/workspace-writer-agent"),
]


def now_shanghai_iso() -> str:
    return datetime.now(ZoneInfo("Asia/Shanghai")).isoformat()


def infer_agent_id(workspace_root: Path) -> str:
    name = workspace_root.name
    if name.startswith("workspace-") and name.endswith("-agent"):
        return name[len("workspace-") : -len("-agent")]
    return name


def discover_workspaces(raw: list[str] | None) -> list[Path]:
    if raw:
        return [Path(item).expanduser().resolve() for item in raw]
    return [path.resolve() for path in DEFAULT_WORKSPACES if path.exists()]


def normalize_skill_names(raw: list[str] | None) -> list[str]:
    names = raw or list(ADAPTER_SKILL_NAMES)
    deduped: list[str] = []
    for name in names:
        if name not in deduped:
            deduped.append(name)
    return deduped


def touch_skill_md(adapter_root: Path) -> str | None:
    skill_md = adapter_root / "SKILL.md"
    if not skill_md.exists():
        return None
    skill_md.touch()
    return str(skill_md)


def load_sessions(agent_id: str) -> dict[str, Any]:
    path = Path.home() / ".openclaw" / "agents" / f"{agent_id}-agent" / "sessions" / "sessions.json"
    if not path.exists():
        return {"path": str(path), "exists": False, "sessions": {}}
    raw = json.loads(path.read_text(encoding="utf-8"))
    sessions = raw.get("sessions") if isinstance(raw, dict) and isinstance(raw.get("sessions"), dict) else raw
    return {"path": str(path), "exists": True, "sessions": sessions or {}}


def explain_snapshot_status(status: str) -> str:
    mapping = {
        "visible": "session snapshot already includes the refreshed skill catalog; current turn is safe to use the skill.",
        "stale_until_next_turn": "adapter metadata is refreshed, but the active session still carries its previous skillsSnapshot until the next benign turn.",
        "no_main_session": "no main session snapshot exists yet; the skill will be picked up the first time that agent main session starts or resumes.",
        "adapter_missing": "workspace adapter is missing; install/refresh the adapter before expecting catalog visibility.",
    }
    return mapping.get(status, status)


def build_refresh_contract(skill_names: list[str]) -> dict[str, Any]:
    focus_skill_name = skill_names[0]
    return {
        "contract_version": REFRESH_CONTRACT_VERSION,
        "skill_name": focus_skill_name,
        "skill_names": skill_names,
        "safe_refresh": True,
        "watch_targets": ["SKILL.md add/change/unlink"],
        "same_turn_hot_swap": False,
        "next_turn_activation": True,
        "stale_state": "stale_until_next_turn",
        "visible_state": "visible",
        "shared_core_python_change_requires_catalog_refresh": False,
        "adapter_metadata_change_requires_catalog_refresh": True,
        "stable_explanation": "Refresh adapter SKILL.md now, but do not claim immediate same-turn availability. A running session only picks up the new available_skills snapshot on its next turn.",
        "mapping_note": "orchestration-frontdoor is the compatibility entry; long-task-skill is the discoverability entry for user phrasing like 调用长任务技能.",
    }


def verification_runbook(skill_names: list[str]) -> list[str]:
    surface = ", ".join(skill_names)
    return [
        f"1. Run run_skill_catalog_refresh.py with --force --touch-skill-md after adapter metadata or discoverability changes for {surface}.",
        "2. Read each workspace session snapshots: visible means the current snapshot already sees that skill; stale_until_next_turn means wait for the next user message / heartbeat / resumed turn.",
        "3. Never promise same-turn hot updates. If status is stale_until_next_turn, tell the operator the refresh is safe but not yet active in that live session.",
        "4. After the next benign turn, rerun the helper or inspect sessions.json again; status should move from stale_until_next_turn to visible once the new snapshot is consumed.",
    ]


def session_snapshot_status(agent_short: str, skill_name: str, adapter_exists: bool) -> dict[str, Any]:
    payload = load_sessions(agent_short)
    sessions = payload.get("sessions") or {}
    session_key = f"agent:{agent_short}-agent:main"
    entry = sessions.get(session_key)
    if not entry:
        status = "no_main_session"
        return {
            "session_store_path": payload.get("path"),
            "session_key": session_key,
            "status": status,
            "adapter_exists": adapter_exists,
            "same_turn_hot_swap": False,
            "next_turn_required": True,
            "safe_explanation": explain_snapshot_status(status),
            "verification_path": "start or resume the main session once, then rerun the helper to see whether the snapshot becomes visible",
        }

    snapshot = entry.get("skillsSnapshot") or {}
    resolved = snapshot.get("resolvedSkills") or []
    names = [item.get("name") for item in resolved if isinstance(item, dict)]
    visible = skill_name in names
    status = "visible" if visible else "stale_until_next_turn" if adapter_exists else "adapter_missing"
    return {
        "session_store_path": payload.get("path"),
        "session_key": session_key,
        "updated_at": entry.get("updatedAt"),
        "snapshot_version": snapshot.get("version"),
        "resolved_skill_count": len(resolved),
        "visible": visible,
        "status": status,
        "same_turn_hot_swap": False,
        "next_turn_required": status != "visible",
        "safe_explanation": explain_snapshot_status(status),
        "verification_path": "if stale_until_next_turn, wait for the next user message / heartbeat / resumed turn and rerun this helper; same-turn hot swap is intentionally unsupported",
    }


def collect_workspace_status(workspace_root: Path, skill_names: list[str]) -> dict[str, Any]:
    agent_short = infer_agent_id(workspace_root)
    agent_id = f"{agent_short}-agent"
    adapters: dict[str, Any] = {}
    for skill_name in skill_names:
        adapter_root = workspace_root / "skills" / skill_name
        skill_md = adapter_root / "SKILL.md"
        adapter_exists = adapter_root.exists() and skill_md.exists()
        adapters[skill_name] = {
            "adapter_root": str(adapter_root),
            "adapter_exists": adapter_exists,
            "skill_md": str(skill_md),
            "skill_md_mtime": skill_md.stat().st_mtime if skill_md.exists() else None,
            "session_snapshot": session_snapshot_status(agent_short, skill_name, adapter_exists=adapter_exists),
        }

    focus_skill_name = skill_names[0]
    focus = adapters[focus_skill_name]
    return {
        "workspace_root": str(workspace_root),
        "agent_short": agent_short,
        "agent_id": agent_id,
        "adapter_root": focus["adapter_root"],
        "adapter_exists": focus["adapter_exists"],
        "skill_md": focus["skill_md"],
        "skill_md_mtime": focus["skill_md_mtime"],
        "session_snapshot": focus["session_snapshot"],
        "adapters": adapters,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Refresh orchestration-frontdoor adapter catalog visibility across workspaces")
    parser.add_argument("workspace", nargs="*", help="Optional workspace roots (defaults to the six shared-agent workspaces)")
    parser.add_argument("--skill-name", action="append", help="Skill name(s) to verify; defaults to orchestration-frontdoor + long-task-skill")
    parser.add_argument("--force", action="store_true", help="Reinstall adapters with --force before verification")
    parser.add_argument("--touch-skill-md", action="store_true", help="Touch adapter SKILL.md after install/verification to bump watcher state")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    workspaces = discover_workspaces(args.workspace)
    if not workspaces:
        raise SystemExit("no workspaces found")

    skill_names = normalize_skill_names(args.skill_name)
    refreshed: list[dict[str, Any]] = []
    for workspace_root in workspaces:
        install_result: dict[str, Any]
        if args.force:
            installed = install_adapters(workspace_root, force=True)
            install_result = {
                "action": "reinstalled",
                "adapters": {name: str(path) for name, path in installed.items()},
            }
        else:
            install_result = {
                "action": "verified",
                "adapters": {name: str(workspace_root / "skills" / name) for name in ADAPTER_SKILL_NAMES},
            }
        touched: dict[str, str | None] | None = None
        if args.touch_skill_md:
            touched = {
                name: touch_skill_md(Path(path))
                for name, path in install_result["adapters"].items()
            }
        status = collect_workspace_status(workspace_root, skill_names)
        status["install_result"] = install_result
        status["touch_result"] = touched
        refreshed.append(status)

    refresh_contract = build_refresh_contract(skill_names)
    result = {
        "ok": True,
        "catalog_refresh_version": "catalog-refresh-engineering-v1",
        "refreshed_at": now_shanghai_iso(),
        "skill_name": skill_names[0],
        "skill_names": skill_names,
        "primary_skill_name": PRIMARY_ADAPTER_SKILL_NAME,
        "watcher_boundary": {
            "safe_refresh": True,
            "refresh_semantics": "next-turn",
            "watch_targets": ["SKILL.md add/change/unlink"],
            "hot_swap_current_turn": False,
        },
        "refresh_contract": refresh_contract,
        "verification_runbook": verification_runbook(skill_names),
        "operator_notes": [
            "Use adapter reinstall/touch when discoverability or skill metadata changed.",
            "Shared-core Python script edits do not need catalog refresh unless the workspace adapter SKILL.md should change.",
            "status=stale_until_next_turn means the agent session is safe but still carrying the previous snapshot until its next turn.",
            "For user phrasing like 调用长任务技能, verify long-task-skill visibility in addition to orchestration-frontdoor compatibility visibility.",
        ],
        "workspaces": refreshed,
    }

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
