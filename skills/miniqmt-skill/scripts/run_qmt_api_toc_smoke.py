#!/usr/bin/env python3
"""Smoke test for pull_qmt_api_toc.py."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "pull_qmt_api_toc.py"


def main() -> None:
    tmpdir = Path(tempfile.mkdtemp(prefix="qmt-api-toc-smoke-"))
    try:
        out = tmpdir / "toc.md"
        subprocess.run(["python3", str(SCRIPT), "--output", str(out)], check=True)
        text = out.read_text(encoding="utf-8")
        assert "QMT Python API 文档目录索引" in text
        assert "ContextInfo 对象" in text
        assert "交易函数" in text
        print(f"ok {out}")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    main()
