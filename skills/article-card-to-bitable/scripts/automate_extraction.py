#!/usr/bin/env python3
"""Thin wrapper so the skill can invoke the workspace-level automate_extraction entrypoint."""

from pathlib import Path
import runpy

ROOT_SCRIPT = Path(__file__).resolve().parents[3] / "scripts" / "automate_extraction.py"

if __name__ == "__main__":
    runpy.run_path(str(ROOT_SCRIPT), run_name="__main__")
