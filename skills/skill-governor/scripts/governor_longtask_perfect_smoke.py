#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path('/root/.openclaw/workspace-tech-explorer-agent')
FILES = [
    ROOT / 'docs' / 'plans' / '2026-04-20-perfect-collab-gap-inventory.md',
    ROOT / 'docs' / 'plans' / '2026-04-20-jobspec-aware-handoff-plan.md',
    ROOT / 'docs' / 'plans' / '2026-04-20-acceptance-closeout-bridge-plan.md',
    ROOT / 'docs' / 'plans' / '2026-04-20-runtime-bridge-real-event-plan.md',
]


def main():
    missing = [str(p) for p in FILES if not p.exists()]
    print(json.dumps({'checked': [str(p) for p in FILES], 'missing': missing, 'ok': len(missing) == 0}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
