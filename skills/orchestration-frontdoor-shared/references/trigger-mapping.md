---
description: 前门技能的触发词、发现规则与请求到任务类型的映射约定。
---

# Trigger Mapping / Discoverability Contract

## One-line contract

The shared orchestration core now exposes **two workspace adapters with one behavior source**:

- `orchestration-frontdoor` → compatibility-first entry for historical prompts / scripts
- `long-task-skill` → discoverability-first entry for user phrasing like **“调用长任务技能”**

Both adapters point at the same shared core and must stay behavior-equivalent.

## Why the old setup was not enough

Before this mapping landed, the six-agent shared solution had already extracted the orchestration behavior into a shared core, but the user-facing trigger layer still had two gaps:

1. **Name mismatch**
   - the visible skill name inside `available_skills` was still `orchestration-frontdoor`
   - user intent naturally said “长任务技能” / “调用长任务技能”
   - this meant the discoverability surface stayed internal / technical instead of productized

2. **Catalog snapshot boundary**
   - even after the workspace adapter existed, live sessions only pick up adapter `SKILL.md` changes on the **next turn**
   - so some agents looked like they “still cannot call it”, even though the adapter had already been installed safely

## Productized mapping rule

When the request is phrased in user language, prefer the discoverability adapter:

- “调用长任务技能”
- “长任务技能”
- “继续这个长任务” / “继续推进长任务”
- queue-first long-running orchestration requests that need reminder / report / inspection / long-form delivery routing

When preserving old scripts / prompts / runbooks, keep using the compatibility adapter:

- `skills/orchestration-frontdoor/...`
- existing queue items, launcher commands, and historical notes

## Engineering rule

- shared behavior changes live in `/root/.openclaw/skills/orchestration-frontdoor-shared/`
- workspace adapters are thin wrappers only
- do **not** fork behavior between `orchestration-frontdoor` and `long-task-skill`
- if wording / trigger mapping changes, refresh workspace adapter `SKILL.md` and then run catalog refresh

## Verification checklist

1. `install_workspace_adapter.py --force` creates both adapter directories in each workspace
2. adapter `SKILL.md` descriptions contain the long-task trigger phrases
3. `run_skill_catalog_refresh.py --force --touch-skill-md` reports session visibility for both entries
4. treat `stale_until_next_turn` as safe / expected, not as a failed install
