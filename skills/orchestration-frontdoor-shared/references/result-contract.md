---
description: 前门技能与执行层之间约定的标准结果结构，定义 status、evidence、risks、next 等字段。
---

# Result Contract

This document fixes the **current observable output contract** of the frontdoor CLI layer.

Scope:
- `scripts/frontdoor_write.py`
- `scripts/apply_task_block.py`
- regression-backed examples under `examples/`

Non-goal:
- inventing a new abstraction layer
- breaking existing CLI compatibility just to make the schema prettier

---

## Top-level fields

### Always or usually present on successful write-path responses
- `task_class`: task class chosen for the payload, such as `report` or `inspection`
- `runtime`: runtime chosen for the payload, such as `current-session` or `cron`
- `target_file`: target file path. In examples it is normalized as `<workspace>/tasks/...`
- `section`: final destination section actually used
- `mode`: `write` or `dry_run`
- `entry_type`: `queue` or `registry`
- `duplicate_mode`: requested duplicate handling mode (`error` / `skip` / `replace`)
- `action`: final action actually taken
- `duplicate_hit`: `null` or a structured hit object
- `entry_preview`: the rendered block that was about to be inserted or used for replacement

### Present on duplicate error responses
- `ok`: `false`
- `error`: human-readable duplicate error text
- `target_file`: allowed target path or logical target path
- `section`: destination section
- `duplicate_hit`: structured hit object

---

## `action` semantics

- `insert`: a new block was inserted
- `noop`: same title and same normalized block content already existed, so no write change was needed
- `skip`: same title existed, caller asked for `--on-duplicate skip`, so no write change was made
- `replace`: same title existed, caller asked for `--on-duplicate replace`, and old block was replaced

### Important boundary
If the title matches but content differs:
- default behavior is still duplicate error
- only explicit `skip` or `replace` changes that outcome

---

## `duplicate_hit` object

When present, `duplicate_hit` has this shape:
- `title`: matched title
- `section`: section where the hit was found
- `start_line`: 1-based starting line of the matched block
- `end_line`: 1-based ending boundary used by the matcher
- `preview`: matched old block text only

### Boundary
`preview` is intentionally trimmed to the matched block itself.
It must not include surrounding section comments or unrelated neighboring entries.

---

## Stable consumer guidance

If an outer wrapper consumes frontdoor results, the safest fields to key on are:
1. `action`
2. `section`
3. `entry_type`
4. `duplicate_hit`
5. `target_file`

Do **not** depend on:
- exact temp directory prefixes in `target_file`
- exact line numbers staying unchanged across fixture revisions
- the precise wording of `error` text beyond duplicate detection intent

---

## Schema examples

See:
- `examples/queue_insert_ready.json`
- `examples/queue_duplicate_noop.json`
- `examples/queue_duplicate_error.json`
- `examples/queue_duplicate_skip.json`
- `examples/queue_duplicate_replace.json`
- `examples/runtime_insert_legacy.json`
- `examples/index.json`

## Profile-aware validation boundary

Use these checks differently:

```bash
python3 skills/orchestration-frontdoor/scripts/run_regression_cases.py --profile current-workspace
python3 skills/orchestration-frontdoor/scripts/run_profile_preflight.py --profile generic-draft
```

Meaning:
- `current-workspace` regression validates the **wired** profile-aware write path
- `generic-draft` preflight validates only semantic routing (`target_file` / `section`) and is **not** evidence that generic writes should be enabled

Important execution boundary:
- a successful frontdoor result still means "entry rendered or inserted"
- it does **not** mean execution has started; worker handoff remains a separate caller responsibility

## Maintenance

Refresh or check example drift with:
```bash
python3 skills/orchestration-frontdoor/scripts/sync_contract_examples.py --check
python3 skills/orchestration-frontdoor/scripts/sync_contract_examples.py --refresh
```

Important:
- examples are derived from real regression output, not handwritten JSON
- path normalization is allowed only for temp-workspace noise removal
- contract drift should be fixed by refreshing examples or intentionally updating the contract, not by silently ignoring mismatches
