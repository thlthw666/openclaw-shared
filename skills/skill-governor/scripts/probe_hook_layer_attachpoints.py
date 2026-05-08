#!/usr/bin/env python3
import json
import re
from pathlib import Path

COMPACT = Path('/usr/lib/node_modules/openclaw/dist/compact-CMxQKbp-.js')
BEFORE_TOOL = Path('/usr/lib/node_modules/openclaw/dist/pi-tools.before-tool-call-CTG1JUPE.js')

TARGETS = {
    'compact': [
        r'installToolResultContextGuard\(params\)',
        r'mutableAgent\.transformContext = \(async \(messages, signal\) => \{',
        r'async function runAgentHarnessAttemptWithFallback\(params\) \{',
    ],
    'before_tool': [
        r'const BEFORE_TOOL_CALL_WRAPPED = Symbol\("beforeToolCallWrapped"\)',
        r'const loadBeforeToolCallRuntime = createLazyRuntimeSurface\(',
        r'async function runBeforeToolCallHook\(args\) \{',
    ],
}


def find_hits(path: Path, patterns):
    text = path.read_text(encoding='utf-8')
    lines = text.splitlines()
    out = []
    for pattern in patterns:
        rx = re.compile(pattern)
        for idx, line in enumerate(lines, start=1):
            if rx.search(line):
                out.append({'pattern': pattern, 'line': idx, 'excerpt': line.strip()[:220]})
                break
    return out


def main():
    payload = {
        'compact': {
            'path': str(COMPACT),
            'exists': COMPACT.exists(),
            'hits': find_hits(COMPACT, TARGETS['compact']) if COMPACT.exists() else [],
        },
        'before_tool_runtime': {
            'path': str(BEFORE_TOOL),
            'exists': BEFORE_TOOL.exists(),
            'hits': find_hits(BEFORE_TOOL, TARGETS['before_tool']) if BEFORE_TOOL.exists() else [],
        },
        'note': 'Probe hook-layer attachpoints closer to pi-agent-core behavior.'
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
