#!/usr/bin/env python3
"""Smoke test for pull_miniqmt_help.py."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "pull_miniqmt_help.py"


def main() -> None:
    tmpdir = Path(tempfile.mkdtemp(prefix="miniqmt-skill-smoke-"))
    try:
        result = subprocess.run(
            ["python3", str(SCRIPT), "--references-dir", str(tmpdir)],
            check=True,
            capture_output=True,
            text=True,
        )
        payload = json.loads(result.stdout)
        assert payload["total"] >= 400, payload
        assert (tmpdir / "00-mece-map.md").exists()
        assert (tmpdir / "03-market-data-and-data-pipelines.md").exists()
        assert (tmpdir / "09-expert-playbook.md").exists()
        assert (tmpdir / "99-full-faq.md").exists()
        print(json.dumps({"ok": True, "total": payload["total"], "tmpdir": str(tmpdir)}, ensure_ascii=False))
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    main()
