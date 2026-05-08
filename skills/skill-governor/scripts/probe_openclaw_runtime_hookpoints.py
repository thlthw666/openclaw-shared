#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

DEFAULT_RUNTIME = Path('/usr/lib/node_modules/openclaw/dist/reply-Dc-Y3T7i.js')
TARGET_MARKERS = [
    'async function runPreparedReply',
    'const runCommands = async (commandInput)',
    'function applySessionHints',
    'function resolveWarningDeliveryTarget',
    'abortedLastRun',
    'deliveryContextFromSession',
    'loadPiEmbeddedRuntime',
]


def probe_runtime(path: Path):
    text = path.read_text(encoding='utf-8')
    lines = text.splitlines()
    hits = []
    for marker in TARGET_MARKERS:
        for idx, line in enumerate(lines, start=1):
            if marker in line:
                hits.append({
                    'marker': marker,
                    'line': idx,
                    'excerpt': line.strip()[:220],
                })
                break
    return {
        'runtime_path': str(path),
        'exists': path.exists(),
        'hit_count': len(hits),
        'hits': hits,
        'note': 'Probe actual installed OpenClaw dist runtime insertion points for Governor/RTK integration.'
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--runtime', default=str(DEFAULT_RUNTIME))
    args = parser.parse_args()
    path = Path(args.runtime)
    if not path.exists():
        print(json.dumps({'runtime_path': str(path), 'exists': False, 'hits': []}, ensure_ascii=False, indent=2))
        return
    print(json.dumps(probe_runtime(path), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
