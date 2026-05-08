#!/usr/bin/env python3
import json
import re
from pathlib import Path

AGENT_RUNNER = Path('/usr/lib/node_modules/openclaw/dist/agent-runner.runtime-DpPR0_pV.js')
PI_RUNNER = Path('/usr/lib/node_modules/openclaw/dist/pi-embedded-runner-CRRqVG8f.js')

TARGETS = {
    'agent_runner_calls': [
        r'const result = await runEmbeddedPiAgent\(\{',
        r'return runReplyAgent\(',
        r'const \{ embeddedContext, senderContext, runBaseParams \} = buildEmbeddedRunExecutionParams\(',
    ],
    'pi_runner_hooks': [
        r'const hookRunner = getGlobalHookRunner\(\);',
        r'const hookCtx = \{',
        r'const hookSelection = await resolveHookModelSelection\(',
        r'async function runEmbeddedPiAgent\(params\) \{',
    ],
}


def find_hits(path: Path, patterns):
    text = path.read_text(encoding='utf-8')
    lines = text.splitlines()
    results = []
    for pattern in patterns:
        rx = re.compile(pattern)
        for idx, line in enumerate(lines, start=1):
            if rx.search(line):
                results.append({'pattern': pattern, 'line': idx, 'excerpt': line.strip()[:220]})
                break
    return results


def main():
    payload = {
        'agent_runner': {
            'path': str(AGENT_RUNNER),
            'exists': AGENT_RUNNER.exists(),
            'hits': find_hits(AGENT_RUNNER, TARGETS['agent_runner_calls']) if AGENT_RUNNER.exists() else [],
        },
        'pi_runner': {
            'path': str(PI_RUNNER),
            'exists': PI_RUNNER.exists(),
            'hits': find_hits(PI_RUNNER, TARGETS['pi_runner_hooks']) if PI_RUNNER.exists() else [],
        },
        'note': 'Runtime callsite attachpoint probe for future single-agent fail-open pilot patch.'
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
