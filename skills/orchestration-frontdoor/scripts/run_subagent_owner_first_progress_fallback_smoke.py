#!/usr/bin/env python3
from pathlib import Path
import runpy
import sys

TARGET = Path('/root/.openclaw/skills/orchestration-frontdoor-shared/scripts/run_subagent_owner_first_progress_fallback_smoke.py')
if not TARGET.exists():
    raise SystemExit(f"shared orchestration-frontdoor script missing: {TARGET}")

SHARED_SCRIPTS = str(TARGET.parent)
LOCAL_SCRIPTS = str(Path(__file__).resolve().parent)
if SHARED_SCRIPTS not in sys.path:
    sys.path.insert(0, SHARED_SCRIPTS)
while LOCAL_SCRIPTS in sys.path:
    sys.path.remove(LOCAL_SCRIPTS)

runpy.run_path(str(TARGET), run_name="__main__")
