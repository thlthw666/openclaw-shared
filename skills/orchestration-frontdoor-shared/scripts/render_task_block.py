#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path

from profile_loader import decide_target_file_with_profile, load_profile

OWNER_FIELD_LABELS = [
    ("label", "Owner"),
    ("agent_id", "Owner-Agent"),
    ("session_key", "Owner-Session-Key"),
    ("session_id", "Owner-Session-Id"),
]
OWNER_INPUT_KEYS = [
    ("owner", "label"),
    ("owner_label", "label"),
    ("owner_agent", "agent_id"),
    ("owner_agent_id", "agent_id"),
    ("owner_session_key", "session_key"),
    ("owner_session_id", "session_id"),
]


def load_payload(path_str: str | None):
    if path_str:
        return json.loads(Path(path_str).read_text(encoding="utf-8"))
    return json.load(sys.stdin)


def as_text(payload, key, default=""):
    value = payload.get(key, default)
    if value is None:
        return default
    if isinstance(value, (list, dict, bool)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def normalize_owner(payload: dict):
    raw_owner = payload.get("owner")
    owner = {}
    if isinstance(raw_owner, dict):
        for key, target in [("label", "label"), ("agent_id", "agent_id"), ("session_key", "session_key"), ("session_id", "session_id")]:
            value = raw_owner.get(key)
            if value not in (None, ""):
                owner[target] = str(value)
    elif raw_owner not in (None, ""):
        owner["label"] = str(raw_owner)

    for key, target in OWNER_INPUT_KEYS:
        value = payload.get(key)
        if value in (None, ""):
            continue
        if key == "owner" and isinstance(value, dict):
            continue
        owner[target] = str(value)

    if owner.get("agent_id") and not owner.get("label"):
        owner["label"] = f"@{owner['agent_id']}"
    return {key: value for key, value in owner.items() if value not in (None, "")}


def render_owner_lines(payload: dict, *, item_prefix: str):
    owner = normalize_owner(payload)
    lines = []
    for key, label in OWNER_FIELD_LABELS:
        value = owner.get(key)
        if value:
            lines.append(f"{item_prefix}{label}: {value}")
    return lines


def render_queue_entry(p):
    lines = [f"- [ ] {as_text(p, 'task_name', '未命名任务')}"]
    for field, label in [
        ("goal", "Goal"),
        ("done", "Done"),
        ("blocked", "Blocked"),
        ("reply", "Reply"),
        ("runtime", "Runtime"),
        ("plan_required", "Plan-Required"),
        ("verification_required", "Verification-Required"),
        ("acceptance_level", "Acceptance-Level"),
    ]:
        value = as_text(p, field)
        if value:
            lines.append(f"  - {label}: {value}")
    lines.extend(render_owner_lines(p, item_prefix="  - "))
    for field, label in [
        ("schedule", "Schedule"),
        ("trigger", "Trigger"),
        ("delivery", "Delivery"),
        ("delivery_template", "Delivery-Template"),
        ("quiet_hours", "Quiet-Hours"),
        ("handoff", "Handoff"),
        ("checkpoint", "Checkpoint"),
        ("return_to_main", "Return-to-main"),
        ("planned", "Planned"),
        ("verified", "Verified"),
        ("delivered", "Delivered"),
    ]:
        value = as_text(p, field)
        if value:
            lines.append(f"  - {label}: {value}")
    return "\n".join(lines)


def render_registry_entry(p):
    title = as_text(p, 'task_name', '未命名任务')
    lines = [f"### {title}"]
    for field, label in [
        ("status", "Status"),
        ("task_class", "Class"),
        ("goal", "Goal"),
        ("done", "Done"),
        ("blocked", "Blocked"),
        ("reply", "Reply"),
        ("runtime", "Runtime"),
        ("plan_required", "Plan-Required"),
        ("verification_required", "Verification-Required"),
        ("acceptance_level", "Acceptance-Level"),
        ("schedule", "Schedule"),
        ("trigger", "Trigger"),
        ("delivery", "Delivery"),
        ("delivery_template", "Delivery-Template"),
        ("quiet_hours", "Quiet-Hours"),
        ("handoff", "Handoff"),
        ("checkpoint", "Checkpoint"),
        ("return_to_main", "Return-to-main"),
        ("planned", "Planned"),
        ("verified", "Verified"),
        ("delivered", "Delivered"),
    ]:
        value = as_text(p, field)
        if value:
            lines.append(f"- {label}: {value}")
    lines.extend(render_owner_lines(p, item_prefix="- "))
    return "\n".join(lines)


def decide_target_file(task_class: str, runtime: str):
    if runtime == "cron":
        return "tasks/RUNTIME_TASKS.md"
    if task_class in {"inspection", "reminder"} and runtime in {"cron", "subagent"}:
        return "tasks/RUNTIME_TASKS.md"
    return "tasks/QUEUE.md"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", help="Path to JSON input. If omitted, read stdin.")
    parser.add_argument("--profile", help="Optional profile path or profile name under profiles/.")
    args = parser.parse_args()

    payload = load_payload(args.input)
    task_class = as_text(payload, "task_class")
    runtime = as_text(payload, "runtime")
    profile = load_profile(args.profile)
    target_file = decide_target_file_with_profile(task_class, runtime, profile) if profile else decide_target_file(task_class, runtime)

    result = {
        "task_class": task_class,
        "runtime": runtime,
        "target_file": target_file,
        "queue_entry": render_queue_entry(payload),
        "registry_entry": render_registry_entry(payload),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
