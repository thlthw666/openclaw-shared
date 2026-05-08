#!/usr/bin/env python3
import argparse
import hashlib
import json
from pathlib import Path

COMPACT = Path('/usr/lib/node_modules/openclaw/dist/compact-CMxQKbp-.js')
BEFORE_TOOL = Path('/usr/lib/node_modules/openclaw/dist/pi-tools.before-tool-call-CTG1JUPE.js')

HOOK_FLAGS = {
    'OPENCLAW_GOVERNOR_RTK_PILOT': '1',
    'OPENCLAW_GOVERNOR_RTK_AGENT_ALLOW': 'tech-explorer-agent',
    'OPENCLAW_GOVERNOR_RTK_COMMANDS': 'read,find,web_fetch',
    'OPENCLAW_GOVERNOR_RTK_FAIL_OPEN': '1',
}


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def probe(path: Path, anchors):
    text = path.read_text(encoding='utf-8')
    lines = text.splitlines()
    hits = []
    for anchor in anchors:
        line_no = None
        excerpt = None
        for idx, line in enumerate(lines, start=1):
            if anchor in line:
                line_no = idx
                excerpt = line.strip()[:220]
                break
        hits.append({'anchor': anchor, 'line': line_no, 'excerpt': excerpt})
    return {
        'path': str(path),
        'exists': path.exists(),
        'sha256': sha256_text(text),
        'anchors': hits,
        'ready': all(item['line'] is not None for item in hits),
    }


def build_dry_run():
    compact = probe(COMPACT, [
        'function installToolResultContextGuard(params) {',
        'mutableAgent.transformContext = (async (messages, signal) => {',
        'async function runAgentHarnessAttemptWithFallback(params) {',
    ])
    before_tool = probe(BEFORE_TOOL, [
        'const BEFORE_TOOL_CALL_WRAPPED = Symbol("beforeToolCallWrapped")',
        'const loadBeforeToolCallRuntime = createLazyRuntimeSurface(',
        'async function runBeforeToolCallHook(args) {',
    ])
    preview = {
        'dry_run': True,
        'ready_for_hook_layer_pilot_patch': compact['ready'] and before_tool['ready'],
        'feature_flags': HOOK_FLAGS,
        'target_scope': {
            'agent_allow': 'tech-explorer-agent',
            'command_allow': ['find', 'read', 'web_fetch'],
            'fail_open': True,
        },
        'files': {
            'compact': compact,
            'before_tool': before_tool,
        },
        'next_step': 'If accepted, generate hook-layer patch preview for compact + before-tool-call wrappers.',
    }
    return preview


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write-out', default=None)
    args = parser.parse_args()
    payload = build_dry_run()
    if args.write_out:
        Path(args.write_out).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
