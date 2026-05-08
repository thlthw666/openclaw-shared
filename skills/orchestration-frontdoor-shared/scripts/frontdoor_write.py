#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path

from render_task_block import (
    as_text,
    decide_target_file,
    load_payload,
    normalize_owner,
    render_queue_entry,
    render_registry_entry,
)
from apply_task_block import (
    ALLOWED_FILES,
    DuplicateEntryError,
    build_allowed_files,
    choose_entry,
    insert_under_section,
    resolve_target,
)
from profile_loader import (
    infer_section_with_profile,
    load_profile,
    decide_target_file_with_profile,
)


def render_payload(payload: dict, profile=None):
    task_class = as_text(payload, "task_class")
    runtime = as_text(payload, "runtime")
    target_file = decide_target_file_with_profile(task_class, runtime, profile) if profile else decide_target_file(task_class, runtime)
    return {
        "task_class": task_class,
        "runtime": runtime,
        "target_file": target_file,
        "owner": normalize_owner(payload) or None,
        "queue_entry": render_queue_entry(payload),
        "registry_entry": render_registry_entry(payload),
    }


def infer_section(payload: dict, target_file: str, profile=None):
    explicit = as_text(payload, "section") or as_text(payload, "target_section")
    if explicit:
        return explicit
    if profile:
        return infer_section_with_profile(as_text(payload, "status"), target_file, profile)

    status = as_text(payload, "status").strip().lower()
    if target_file == "tasks/RUNTIME_TASKS.md":
        if status in {"inactive", "legacy"}:
            return "Inactive / Legacy Cron Rules"
        if status in {"archived", "archived-example", "archive"}:
            return "Archived Delivery Patterns"
        return "Active Cron Rules"

    if status in {"in_progress", "in-progress", "working", "active"}:
        return "In Progress"
    if status in {"blocked"}:
        return "Blocked"
    if status in {"done", "complete", "completed"}:
        return "Done"
    return "Ready"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", help="Path to task JSON. If omitted, read stdin.")
    parser.add_argument("--section", help="Override inferred section.")
    parser.add_argument("--target-file", help="Override inferred target file.")
    parser.add_argument("--entry-type", choices=["queue", "registry"], help="Force queue or registry entry.")
    parser.add_argument("--on-duplicate", choices=["error", "skip", "replace"], default="error", help="How to handle duplicate titles in the same section.")
    parser.add_argument("--profile", help="Optional profile path or profile name under profiles/.")
    parser.add_argument("--write", action="store_true", help="Actually write to target file.")
    parser.add_argument("--output", help="Write result to another path instead of overwriting target.")
    args = parser.parse_args()

    payload = load_payload(args.input)
    profile = load_profile(args.profile)
    rendered = render_payload(payload, profile=profile)
    allowed_files = build_allowed_files(profile) if profile else ALLOWED_FILES
    target_file = resolve_target(rendered, args.target_file, allowed_files=allowed_files)
    section = args.section or infer_section(payload, target_file, profile=profile)
    if section not in allowed_files[target_file]:
        raise ValueError(f"section not allowed for {target_file}: {section}")

    entry = choose_entry(rendered, target_file, args.entry_type)
    base = Path.cwd()
    target_path = (base / target_file).resolve()
    content = target_path.read_text(encoding="utf-8")
    updated, info = insert_under_section(content, section, entry, target_file=target_file, on_duplicate=args.on_duplicate)

    output_path = Path(args.output).resolve() if args.output else target_path
    if args.write or args.output:
        output_path.write_text(updated, encoding="utf-8")

    result = {
        "task_class": rendered["task_class"],
        "runtime": rendered["runtime"],
        "target_file": str(output_path),
        "section": section,
        "mode": "write" if (args.write or args.output) else "dry_run",
        "entry_type": args.entry_type or ("registry" if target_file.endswith("RUNTIME_TASKS.md") else "queue"),
        "duplicate_mode": args.on_duplicate,
        "action": info["action"],
        "duplicate_hit": info["duplicate_hit"],
        "entry_preview": entry,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except DuplicateEntryError as exc:
        print(json.dumps(exc.to_dict(), ensure_ascii=False, indent=2))
        sys.exit(1)
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
