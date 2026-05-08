#!/usr/bin/env python3
import argparse
import hashlib
import json
import re
from pathlib import Path

DEFAULT_RUNTIME = Path('/usr/lib/node_modules/openclaw/dist/reply-Dc-Y3T7i.js')

ANCHORS = {
    'runPreparedReply_start': r'async function runPreparedReply\(params\) \{',
    'runCommands_closure': r'const runCommands = async \(commandInput\) => \{',
    'applySessionHints_call': r'let prefixedBodyBase = await applySessionHints\(',
    'reply_prompt_rebuild': r'const rebuildPromptBodies = async \(\) => \{',
    'delivery_context_import': r'deliveryContextFromSession',
}

FEATURE_FLAGS = {
    'OPENCLAW_GOVERNOR_RTK_PILOT': '1',
    'OPENCLAW_GOVERNOR_RTK_AGENT_ALLOW': 'tech-explorer-agent',
    'OPENCLAW_GOVERNOR_RTK_COMMANDS': 'find,read,web_fetch',
    'OPENCLAW_GOVERNOR_RTK_FAIL_OPEN': '1',
}


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def locate_anchors(text: str):
    lines = text.splitlines()
    hits = []
    for name, pattern in ANCHORS.items():
        rx = re.compile(pattern)
        found = None
        for idx, line in enumerate(lines, start=1):
            if rx.search(line):
                found = {
                    'name': name,
                    'line': idx,
                    'excerpt': line.strip()[:220],
                }
                break
        hits.append(found or {'name': name, 'line': None, 'excerpt': None})
    return hits


def build_manifest(runtime_path: Path):
    text = runtime_path.read_text(encoding='utf-8')
    anchors = locate_anchors(text)
    missing = [a['name'] for a in anchors if a['line'] is None]
    return {
        'runtime_path': str(runtime_path),
        'exists': runtime_path.exists(),
        'sha256': sha256_text(text),
        'anchor_count': len(anchors),
        'anchors': anchors,
        'missing_anchors': missing,
        'ready_for_pilot_patch': len(missing) == 0,
        'feature_flags': FEATURE_FLAGS,
        'integration_strategy': {
            'mode': 'pilot-only',
            'fail_open': True,
            'agent_allow': 'tech-explorer-agent',
            'command_allow': ['find', 'read', 'web_fetch'],
        },
        'next_step': 'If all anchors exist, generate preview patch or apply a fail-open single-agent pilot patch.'
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--runtime', default=str(DEFAULT_RUNTIME))
    parser.add_argument('--write-out', default=None)
    args = parser.parse_args()

    runtime_path = Path(args.runtime)
    if not runtime_path.exists():
        payload = {'runtime_path': str(runtime_path), 'exists': False, 'anchors': [], 'ready_for_pilot_patch': False}
    else:
        payload = build_manifest(runtime_path)

    if args.write_out:
        Path(args.write_out).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
