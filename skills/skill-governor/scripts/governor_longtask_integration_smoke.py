#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path('/root/.openclaw/workspace-tech-explorer-agent')
FILES = [
    ROOT / 'docs' / 'plans' / '2026-04-20-governor-longtask-boundary-inventory.md',
    ROOT / 'docs' / 'plans' / '2026-04-20-governor-longtask-shared-contract-v1.md',
    ROOT / 'docs' / 'plans' / '2026-04-20-task-truth-convergence-plan.md',
    ROOT / 'docs' / 'plans' / '2026-04-20-governor-longtask-integration-runbook.md',
    ROOT / 'docs' / 'plans' / '2026-04-20-governor-longtask-entrypoint.md',
]


def main():
    missing = [str(p) for p in FILES if not p.exists()]
    result = {
        'checked': [str(p) for p in FILES],
        'missing': missing,
        'ok': len(missing) == 0,
        'note': 'Integration smoke passes when boundary, shared contract, task truth, runbook, and entrypoint docs all exist.'
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
