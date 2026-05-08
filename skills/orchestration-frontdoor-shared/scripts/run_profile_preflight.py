#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path

from profile_loader import decide_target_file_with_profile, infer_section_with_profile, load_profile

CASES = [
    {
        "name": "queue_ready_report",
        "payload": {
            "task_class": "report",
            "runtime": "current-session",
            "status": "ready",
        },
        "expected": {
            "current-workspace": {
                "target_file": "tasks/QUEUE.md",
                "section": "Ready",
            },
            "generic-draft": {
                "target_file": "<project>/QUEUE.md",
                "section": "Ready",
            },
        },
    },
    {
        "name": "queue_in_progress_report",
        "payload": {
            "task_class": "report",
            "runtime": "current-session",
            "status": "in_progress",
        },
        "expected": {
            "current-workspace": {
                "target_file": "tasks/QUEUE.md",
                "section": "In Progress",
            },
            "generic-draft": {
                "target_file": "<project>/QUEUE.md",
                "section": "In Progress",
            },
        },
    },
    {
        "name": "runtime_inactive_inspection",
        "payload": {
            "task_class": "inspection",
            "runtime": "cron",
            "status": "inactive",
        },
        "expected": {
            "current-workspace": {
                "target_file": "tasks/RUNTIME_TASKS.md",
                "section": "Inactive / Legacy Cron Rules",
            },
            "generic-draft": {
                "target_file": "<project>/RUNTIME_TASKS.md",
                "section": "Inactive Rules",
            },
        },
    },
    {
        "name": "runtime_archived_report",
        "payload": {
            "task_class": "report",
            "runtime": "cron",
            "status": "archived",
        },
        "expected": {
            "current-workspace": {
                "target_file": "tasks/RUNTIME_TASKS.md",
                "section": "Archived Delivery Patterns",
            },
            "generic-draft": {
                "target_file": "<project>/RUNTIME_TASKS.md",
                "section": "Archived Patterns",
            },
        },
    },
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", required=True, help="Profile name/path to preflight")
    args = parser.parse_args()

    profile = load_profile(args.profile)
    profile_name = profile.get("profile_name") or Path(args.profile).stem
    results = []

    for case in CASES:
        expected = case["expected"].get(profile_name)
        if expected is None:
            raise AssertionError(f"no expectations for profile: {profile_name} / case: {case['name']}")
        payload = case["payload"]
        target_file = decide_target_file_with_profile(payload["task_class"], payload["runtime"], profile)
        section = infer_section_with_profile(payload["status"], target_file, profile)
        if target_file != expected["target_file"]:
            raise AssertionError(f"{case['name']}: expected target {expected['target_file']}, got {target_file}")
        if section != expected["section"]:
            raise AssertionError(f"{case['name']}: expected section {expected['section']}, got {section}")
        results.append({
            "name": case["name"],
            "target_file": target_file,
            "section": section,
        })

    print(json.dumps({"ok": True, "profile": profile_name, "case_count": len(results), "cases": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
