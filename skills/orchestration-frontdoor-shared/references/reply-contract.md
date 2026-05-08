---
description: 混合来源回复的统一契约，约束主代理、子代理与交付层如何汇总对外表达。
---

# reply-contract-v2

## Problem

Subagent progress / closeout broadcasting can see a **mixed-source** transcript:
- current event may be internal (`cli`, runtime, subagent context, system note)
- last real user target may be an earlier external event (for example a Feishu DM)

If we only look at `current_event`, we can accidentally reply to the wrong surface.

## Contract Shape

`reply-contract-v2` keeps legacy top-level fields (`mode`, `reply_to_current`, `latest_external_event`) but adds typed entities:

- `internal_event`
  - current internal event descriptor when the latest event is not user-facing
- `external_user`
  - normalized external user/channel identity
- `reply_target`
  - the actual reply authority (`current_event`, `latest_external_event`, `assistant_note_only`)
- `channel_target`
  - transport-safe target for last-mile delivery (currently Feishu supported)

## Modes

### `reply_to_current`
Use when the current event is already an external user event.

### `relay_to_latest_external`
Use when the current event is internal, but a previous external event exists.
The internal event is **not** a safe reply target; delivery must relay via `latest_external_event` / `channel_target`.

### `assistant_note_only`
Use when the current event is internal and there is no safe reusable external target.
Only transcript/system note behavior is allowed.

## Validation Rules

The validator enforces:
- `contract_version == reply-contract-v2`
- `reply_to_current` mode must set `reply_target.kind=current_event`
- `relay_to_latest_external` must set `requires_external_relay=true`
- `assistant_note_only` must not fabricate a reply target
- `channel_target.target_id` must match `external_user.sender_id`

## Last-mile Delivery

`subagent_last_mile_delivery.py` now prefers `channel_target`.
That means Feishu delivery no longer has to reverse-engineer the transport target from a loosely-typed `latest_external_event.source` blob.

## Safe Rule

When `internal_event` exists, do **not** bind `reply_to_current` to it.
Treat `reply_target` as the single authoritative field for where the user-facing reply should go.
