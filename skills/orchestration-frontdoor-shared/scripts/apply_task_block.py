#!/usr/bin/env python3
import argparse
import json
import re
import sys
from pathlib import Path

from profile_loader import build_allowed_files, load_profile

ALLOWED_FILES = {
    "tasks/QUEUE.md": {"Ready", "In Progress", "Blocked", "Done"},
    "tasks/RUNTIME_TASKS.md": {
        "Active Cron Rules",
        "Inactive / Legacy Cron Rules",
        "Archived Delivery Patterns",
    },
}

QUEUE_TITLE_RE = re.compile(r"^\s*-\s*\[[^\]]*\]\s+(.*)$")
REGISTRY_TITLE_RE = re.compile(r"^\s*###\s+(.*)$")


class DuplicateEntryError(ValueError):
    def __init__(self, title: str, section: str, target_file: str, duplicate_hit: dict):
        super().__init__(f"duplicate entry detected: {title}")
        self.title = title
        self.section = section
        self.target_file = target_file
        self.duplicate_hit = duplicate_hit

    def to_dict(self):
        return {
            "ok": False,
            "error": str(self),
            "target_file": self.target_file,
            "section": self.section,
            "duplicate_hit": self.duplicate_hit,
        }


def load_rendered(path: str):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def resolve_target(rendered, explicit_target=None, allowed_files=None):
    allowed = allowed_files or ALLOWED_FILES
    target = explicit_target or rendered.get("target_file")
    if target not in allowed:
        raise ValueError(f"target file not allowed: {target}")
    return target


def choose_entry(rendered, target_file, entry_type=None):
    if entry_type:
        if entry_type not in {"queue", "registry"}:
            raise ValueError(f"invalid entry type: {entry_type}")
        return rendered["queue_entry"] if entry_type == "queue" else rendered["registry_entry"]
    return rendered["registry_entry"] if target_file.endswith("RUNTIME_TASKS.md") else rendered["queue_entry"]


def parse_entry_title_from_line(line: str):
    stripped = line.strip()
    m = REGISTRY_TITLE_RE.match(stripped)
    if m:
        return "registry", m.group(1).strip()
    m = QUEUE_TITLE_RE.match(stripped)
    if m:
        return "queue", m.group(1).strip()
    return None, None


def extract_entry_title(entry: str):
    for line in entry.splitlines():
        kind, title = parse_entry_title_from_line(line)
        if title:
            return kind, title
    raise ValueError("unable to extract entry title")


def split_with_section_bounds(text: str, section: str):
    lines = text.splitlines()
    header = f"## {section}"
    idx = None
    for i, line in enumerate(lines):
        if line.strip() == header:
            idx = i
            break
    if idx is None:
        raise ValueError(f"section not found: {section}")

    end = idx + 1
    while end < len(lines):
        if lines[end].startswith("## ") and end > idx + 1:
            break
        end += 1
    return lines, idx, end


def find_existing_entry(lines, section_start: int, section_end: int, expected_title: str):
    match_idx = None
    match_kind = None
    for i in range(section_start + 1, section_end):
        kind, title = parse_entry_title_from_line(lines[i])
        if title == expected_title:
            match_idx = i
            match_kind = kind
            break
    if match_idx is None:
        return None

    block_end = match_idx + 1
    while block_end < section_end:
        line = lines[block_end]
        kind, title = parse_entry_title_from_line(line)
        if title and kind == match_kind:
            break
        if line.lstrip().startswith("<!--"):
            break
        block_end += 1
    return match_idx, block_end, match_kind


def build_duplicate_hit(lines, start: int, end: int, title: str, section: str):
    preview_lines = lines[start:end]
    return {
        "title": title,
        "section": section,
        "start_line": start + 1,
        "end_line": end,
        "preview": "\n".join(preview_lines),
    }


def normalize_block_text(text: str):
    return "\n".join(line.rstrip() for line in text.strip().splitlines())


def insert_under_section(text: str, section: str, entry: str, target_file: str, on_duplicate: str = "error"):
    lines, idx, insert_at = split_with_section_bounds(text, section)
    _, title = extract_entry_title(entry)
    existing = find_existing_entry(lines, idx, insert_at, title)

    if existing:
        start, end, _ = existing
        duplicate_hit = build_duplicate_hit(lines, start, end, title, section)
        existing_text = "\n".join(lines[start:end])
        if normalize_block_text(existing_text) == normalize_block_text(entry):
            return text.rstrip() + "\n", {"action": "noop", "duplicate_hit": duplicate_hit}
        if on_duplicate == "error":
            raise DuplicateEntryError(title=title, section=section, target_file=target_file, duplicate_hit=duplicate_hit)
        if on_duplicate == "skip":
            return text.rstrip() + "\n", {"action": "skip", "duplicate_hit": duplicate_hit}
        if on_duplicate == "replace":
            replacement = entry.splitlines() + [""]
            new_lines = lines[:start] + replacement + lines[end:]
            return "\n".join(new_lines).rstrip() + "\n", {"action": "replace", "duplicate_hit": duplicate_hit}
        raise ValueError(f"invalid on-duplicate mode: {on_duplicate}")

    block = [""] + entry.splitlines() + [""]
    new_lines = lines[:insert_at] + block + lines[insert_at:]
    return "\n".join(new_lines).rstrip() + "\n", {"action": "insert", "duplicate_hit": None}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rendered", required=True, help="Path to rendered JSON from render_task_block.py")
    parser.add_argument("--section", required=True, help="Target section heading without ##")
    parser.add_argument("--target-file", help="Override target file")
    parser.add_argument("--entry-type", choices=["queue", "registry"], help="Force queue or registry entry")
    parser.add_argument("--on-duplicate", choices=["error", "skip", "replace"], default="error", help="How to handle duplicate entry titles in the same section")
    parser.add_argument("--profile", help="Optional profile path or profile name under profiles/.")
    parser.add_argument("--write", action="store_true", help="Actually write changes instead of dry-run")
    parser.add_argument("--output", help="Write result to another file instead of overwriting target")
    args = parser.parse_args()

    rendered = load_rendered(args.rendered)
    profile = load_profile(args.profile)
    allowed_files = build_allowed_files(profile) if profile else ALLOWED_FILES
    target_file = resolve_target(rendered, args.target_file, allowed_files=allowed_files)
    allowed_sections = allowed_files[target_file]
    if args.section not in allowed_sections:
        raise ValueError(f"section not allowed for {target_file}: {args.section}")

    base = Path.cwd()
    target_path = (base / target_file).resolve()
    content = target_path.read_text(encoding="utf-8")
    entry = choose_entry(rendered, target_file, args.entry_type)
    updated, info = insert_under_section(content, args.section, entry, target_file=target_file, on_duplicate=args.on_duplicate)

    output_path = Path(args.output).resolve() if args.output else target_path
    if args.write or args.output:
        output_path.write_text(updated, encoding="utf-8")

    result = {
        "target_file": str(output_path),
        "section": args.section,
        "mode": "write" if (args.write or args.output) else "dry_run",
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
