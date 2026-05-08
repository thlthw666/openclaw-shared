#!/usr/bin/env python3
import json
from collections import Counter
from pathlib import Path

LOG = Path('/root/.openclaw/logs/rtk-governor-pilot.jsonl')


def family(preview: str) -> str:
    p = (preview or '').lower()
    if 'trajectory_logger' in p or '/root/.openclaw/shared-python/' in p:
        return 'shared_python_runner'
    if 'set -euo pipefail' in p and 'python3' in p:
        return 'shell_wrapper_python'
    if 'python3 skills/' in p:
        return 'python_skill_script'
    if 'openclaw status' in p or 'openclaw gateway status' in p:
        return 'openclaw_status'
    if 'tail -n' in p:
        return 'tail_chain'
    if 'grep ' in p or 'sed -n' in p:
        return 'text_filter_chain'
    if 'find ' in p:
        return 'find_chain'
    if 'npm test' in p or 'pytest' in p or 'cargo test' in p or 'test_governor_pi_hook_adapter' in p:
        return 'test_output_chain'
    return 'unknown'


def main():
    counts = Counter()
    rows = []
    for line in LOG.read_text().splitlines():
        try:
            o = json.loads(line)
        except Exception:
            continue
        if o.get('agentId') != 'tech-explorer-agent':
            continue
        if o.get('event') != 'tool_result_persist_skipped' or o.get('toolName') != 'exec':
            continue
        fam = family(o.get('command_preview', ''))
        counts[fam] += 1
        rows.append({'family': fam, 'preview': o.get('command_preview', ''), 'toolCallId': o.get('toolCallId')})
    out = {
        'families': counts,
        'samples': rows[-30:],
    }
    print(json.dumps(out, ensure_ascii=False, indent=2, default=lambda x: dict(x)))


if __name__ == '__main__':
    main()
