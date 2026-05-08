#!/usr/bin/env python3
"""Snapshot the Dinox CLI command surface in a normalized form.

Default output is markdown for quick agent review.
Use --json for machine-readable output.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
DINO_PY = SCRIPT_DIR / "dino.py"


def run_schema() -> dict[str, Any]:
    cmd = [sys.executable, str(DINO_PY), "--format", "json", "schema", "--offline"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit(result.stderr.strip() or result.stdout.strip() or "failed to run Dinox schema")
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"failed to parse Dinox schema JSON: {exc}") from exc
    if not payload.get("ok"):
        raise SystemExit(json.dumps(payload, ensure_ascii=False, indent=2))
    return payload.get("data") or {}


def normalize_commands(schema: dict[str, Any]) -> list[dict[str, Any]]:
    commands = schema.get("commands") or []
    normalized: list[dict[str, Any]] = []
    for item in commands:
        path = str(item.get("path") or "").strip()
        command = str(item.get("command") or "").strip()
        risk = str(item.get("risk") or "unknown").strip() or "unknown"
        auth = str(item.get("auth") or "unknown").strip() or "unknown"
        summary = " ".join(str(item.get("summary") or "").split())
        module = path.split(".", 1)[0] if path else "unknown"
        normalized.append(
            {
                "module": module,
                "path": path,
                "command": command,
                "risk": risk,
                "auth": auth,
                "summary": summary,
            }
        )
    normalized.sort(key=lambda x: (x["module"], x["path"], x["command"]))
    return normalized


def as_markdown(commands: list[dict[str, Any]]) -> str:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in commands:
        grouped[item["module"]].append(item)

    lines = [
        "# Dinox CLI Command Snapshot",
        "",
        f"- Total commands: {len(commands)}",
        "- Source: `dino schema --offline --format json`",
        "- Output role: low-level command catalog for agents and adapter docs",
        "",
    ]
    for module in sorted(grouped):
        lines.append(f"## {module}")
        lines.append("")
        for item in grouped[module]:
            lines.append(
                f"- `{item['path']}` → `{item['command']}` | risk=`{item['risk']}` | auth=`{item['auth']}`"
            )
            if item["summary"]:
                lines.append(f"  - {item['summary']}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Snapshot Dinox CLI commands")
    parser.add_argument("--json", action="store_true", help="print normalized JSON instead of markdown")
    args = parser.parse_args()

    schema = run_schema()
    commands = normalize_commands(schema)
    if args.json:
        payload = {
            "ok": True,
            "version": schema.get("version"),
            "count": len(commands),
            "commands": commands,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return
    print(as_markdown(commands), end="")


if __name__ == "__main__":
    main()
