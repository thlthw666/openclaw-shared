#!/usr/bin/env python3
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

CORE_ROOT = Path(__file__).resolve().parent.parent
CORE_SKILL_NAME = "orchestration-frontdoor-shared"
PRIMARY_ADAPTER_SKILL_NAME = "orchestration-frontdoor"
DISCOVERABILITY_ADAPTER_SKILL_NAME = "long-task-skill"
ADAPTER_SKILL_NAMES = [PRIMARY_ADAPTER_SKILL_NAME, DISCOVERABILITY_ADAPTER_SKILL_NAME]

ADAPTER_SKILL_TEMPLATES = {
    PRIMARY_ADAPTER_SKILL_NAME: """---
name: orchestration-frontdoor
description: Lightweight frontdoor for file-based orchestration across agent workspaces. Alias this as the long-task skill when a user says “调用长任务技能”, “长任务技能”, “继续这个长任务”, or asks for queue-first reminder/report/inspection/long-form delivery routing into current-session, subagent, or cron.
---

# Orchestration Frontdoor

This workspace adapter keeps the familiar `skills/orchestration-frontdoor/...` entrypoints while delegating the real logic to the shared core at `{core_root}`.

## Use This Adapter For

- triggering the compatibility-facing `orchestration-frontdoor` skill inside this workspace
- matching user intent that naturally says “长任务技能” / “调用长任务技能” even when historical prompts still point at the old internal name
- running existing workspace-relative commands such as:
  - `python3 skills/orchestration-frontdoor/scripts/frontdoor_write.py ...`
  - `python3 skills/orchestration-frontdoor/scripts/subagent_progress_runner.py ...`
  - `python3 skills/orchestration-frontdoor/scripts/subagent_closeout_runner.py ...`
- keeping old task prompts, queue items, and session notes non-breaking after shared extraction

## Shared vs Local Boundary

Shared core owns:
- task classification / runtime selection logic
- queue/runtime write helpers
- subagent handoff / progress / closeout helpers
- regression fixtures, examples, and shared references
- the trigger mapping contract that makes “长任务技能” a stable discoverability phrase

This workspace adapter owns:
- the trigger surface (`skills/orchestration-frontdoor/`)
- workspace-relative script paths for compatibility
- optional local profile JSON mirrors under `profiles/`
- workspace data files such as `tasks/`, `SESSION-STATE.md`, `memory/`

## Trigger Mapping

Treat this adapter as the compatibility twin of the user-facing `long-task-skill` entry.
Trigger phrases that should route here include:
- “调用长任务技能”
- “长任务技能”
- “继续这个长任务” / “继续推进长任务”
- long-running delivery / queue-first orchestration requests that need reminder / report / inspection / long-form routing

## Shared Core Files

Read the shared core when you need the full workflow or reference docs:
- core skill: `{core_root}/SKILL.md`
- shared boundary: `{core_root}/references/shared-boundary.md`
- shared governance: `{core_root}/references/shared-governance.md`
- trigger mapping: `{core_root}/references/trigger-mapping.md`
- task classes: `{core_root}/references/task-classes.md`
- runtime choice: `{core_root}/references/runtime-selection.md`
- file mapping: `{core_root}/references/file-mapping.md`
- write boundaries: `{core_root}/references/write-boundaries.md`
- task ledger read model: `{core_root}/references/task-ledger.md`
- mixed-source reply contract: `{core_root}/references/reply-contract.md`
- catalog refresh lifecycle: `{core_root}/references/skill-catalog-refresh.md`
- execution bridge: `{core_root}/references/execution-bridge.md`
- subagent launcher: `{core_root}/references/subagent-launcher.md`
- subagent progress: `{core_root}/references/subagent-progress.md`
- subagent closeout: `{core_root}/references/subagent-closeout.md`

## Adapter Rule

Prefer the local wrapper scripts when an existing workspace prompt or automation already references `skills/orchestration-frontdoor/scripts/...`.
Use the shared core as the source-of-truth when editing behavior, references, fixtures, tests, or trigger/discoverability mapping.
""",
    DISCOVERABILITY_ADAPTER_SKILL_NAME: """---
name: long-task-skill
description: Unified user-facing long-task skill for file-based orchestration across agent workspaces. Use when a user says “调用长任务技能”, “长任务技能”, “继续这个长任务”, wants a long-running task handed off queue-first, or needs reminder/report/inspection/long-form delivery routed into current-session, subagent, or cron. This is the discoverability wrapper over the shared orchestration-frontdoor core.
---

# Long Task Skill

This workspace adapter is the user-facing trigger surface for the shared orchestration core at `{core_root}`.
It exists so agents can match “长任务技能” directly instead of relying on the internal name `orchestration-frontdoor`.

## Use This Adapter For

- direct intent like “调用长任务技能” / “长任务技能” / “继续这个长任务”
- queue-first long-running orchestration that should decide between current-session / subagent / cron
- reminder / report / inspection / long-form delivery tasks that need the shared orchestration frontdoor
- wrapper commands such as:
  - `python3 skills/long-task-skill/scripts/frontdoor_write.py ...`
  - `python3 skills/long-task-skill/scripts/subagent_progress_runner.py ...`
  - `python3 skills/long-task-skill/scripts/subagent_closeout_runner.py ...`

## Relationship To `orchestration-frontdoor`

- `long-task-skill` is the discoverability-first entry
- `orchestration-frontdoor` remains the compatibility-first entry
- both point to the same shared source-of-truth and wrapper scripts
- historical automations may keep using `skills/orchestration-frontdoor/...`; new natural-language triggering should prefer this long-task entry

## Shared Core Files

Read the shared core when you need the full workflow or reference docs:
- core skill: `{core_root}/SKILL.md`
- shared boundary: `{core_root}/references/shared-boundary.md`
- shared governance: `{core_root}/references/shared-governance.md`
- trigger mapping: `{core_root}/references/trigger-mapping.md`
- skill catalog refresh lifecycle: `{core_root}/references/skill-catalog-refresh.md`
- task classes: `{core_root}/references/task-classes.md`
- runtime choice: `{core_root}/references/runtime-selection.md`
- file mapping: `{core_root}/references/file-mapping.md`
- write boundaries: `{core_root}/references/write-boundaries.md`
- task ledger read model: `{core_root}/references/task-ledger.md`
- mixed-source reply contract: `{core_root}/references/reply-contract.md`
- execution bridge: `{core_root}/references/execution-bridge.md`
- subagent launcher: `{core_root}/references/subagent-launcher.md`
- subagent progress: `{core_root}/references/subagent-progress.md`
- subagent closeout: `{core_root}/references/subagent-closeout.md`

## Adapter Rule

Use this adapter when the request is phrased in user language (“长任务技能”).
Use `orchestration-frontdoor` only when preserving legacy prompt/script paths.
""",
}

WRAPPER_TEMPLATE = """#!/usr/bin/env python3
from pathlib import Path
import runpy
import sys

TARGET = Path({target!r})
if not TARGET.exists():
    raise SystemExit(f\"shared orchestration-frontdoor script missing: {{TARGET}}\")

SHARED_SCRIPTS = str(TARGET.parent)
LOCAL_SCRIPTS = str(Path(__file__).resolve().parent)
if SHARED_SCRIPTS not in sys.path:
    sys.path.insert(0, SHARED_SCRIPTS)
while LOCAL_SCRIPTS in sys.path:
    sys.path.remove(LOCAL_SCRIPTS)

runpy.run_path(str(TARGET), run_name=\"__main__\")
"""


def iter_core_scripts() -> list[Path]:
    scripts_dir = CORE_ROOT / "scripts"
    return sorted(
        path for path in scripts_dir.glob("*.py")
        if path.name != "install_workspace_adapter.py"
    )


def install_adapter_dir(workspace_root: Path, adapter_skill_name: str, force: bool = False) -> Path:
    adapter_root = workspace_root / "skills" / adapter_skill_name
    if adapter_root.exists():
        if not force:
            raise SystemExit(f"adapter already exists: {adapter_root} (use --force to replace)")
        shutil.rmtree(adapter_root)

    (adapter_root / "scripts").mkdir(parents=True, exist_ok=True)
    (adapter_root / "profiles").mkdir(parents=True, exist_ok=True)

    skill_md_template = ADAPTER_SKILL_TEMPLATES[adapter_skill_name]
    (adapter_root / "SKILL.md").write_text(
        skill_md_template.format(core_root=str(CORE_ROOT)),
        encoding="utf-8",
    )

    for script_path in iter_core_scripts():
        wrapper_path = adapter_root / "scripts" / script_path.name
        wrapper_path.write_text(
            WRAPPER_TEMPLATE.format(target=str(script_path.resolve())),
            encoding="utf-8",
        )
        wrapper_path.chmod(0o755)

    for profile_path in sorted((CORE_ROOT / "profiles").glob("*.json")):
        shutil.copy2(profile_path, adapter_root / "profiles" / profile_path.name)

    return adapter_root


def install_adapters(workspace_root: Path, force: bool = False) -> dict[str, Path]:
    installed: dict[str, Path] = {}
    for adapter_skill_name in ADAPTER_SKILL_NAMES:
        installed[adapter_skill_name] = install_adapter_dir(
            workspace_root,
            adapter_skill_name=adapter_skill_name,
            force=force,
        )
    return installed


def install_adapter(workspace_root: Path, force: bool = False) -> Path:
    """Back-compat helper: install all adapters, return the primary compatibility adapter root."""
    installed = install_adapters(workspace_root, force=force)
    return installed[PRIMARY_ADAPTER_SKILL_NAME]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Install thin orchestration-frontdoor workspace adapters")
    parser.add_argument("workspace", nargs="+", help="Workspace root(s) that should receive the adapter")
    parser.add_argument("--force", action="store_true", help="Replace an existing adapter directory")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    for raw in args.workspace:
        workspace_root = Path(raw).expanduser().resolve()
        installed = install_adapters(workspace_root, force=args.force)
        for adapter_root in installed.values():
            print(adapter_root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
