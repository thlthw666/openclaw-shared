#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from hook_layer_patch_dry_run import build_dry_run


def render_preview(payload: dict) -> str:
    compact = payload['files']['compact']
    before_tool = payload['files']['before_tool']
    lines = []
    lines.append('# Hook-Layer Pilot Patch Preview')
    lines.append('')
    lines.append(f"- Compact runtime: `{compact['path']}`")
    lines.append(f"- Compact sha256: `{compact['sha256']}`")
    lines.append(f"- Before-tool runtime: `{before_tool['path']}`")
    lines.append(f"- Before-tool sha256: `{before_tool['sha256']}`")
    lines.append('')
    lines.append('## Feature Flags')
    lines.append('')
    for k, v in payload['feature_flags'].items():
        lines.append(f'- `{k}={v}`')
    lines.append('')
    lines.append('## Compact Layer Attach Plan')
    lines.append('')
    for item in compact['anchors']:
        lines.append(f"- line `{item['line']}`: `{item['excerpt']}`")
    lines.append('')
    lines.append('Pseudo intent:')
    lines.append('```js')
    lines.append('// wrap mutableAgent.transformContext with governor_pi_runtime_bindings patchFields.transformContext')
    lines.append('// only when pilot gate passes; otherwise keep original transformContext')
    lines.append('```')
    lines.append('')
    lines.append('## Before-Tool Layer Attach Plan')
    lines.append('')
    for item in before_tool['anchors']:
        lines.append(f"- line `{item['line']}`: `{item['excerpt']}`")
    lines.append('')
    lines.append('Pseudo intent:')
    lines.append('```js')
    lines.append('// merge governor_pi_runtime_bindings patchFields.beforeToolCall into existing before-tool-call runtime wrapper')
    lines.append('// keep fail-open behavior: any shim error => original beforeToolCall path')
    lines.append('```')
    lines.append('')
    lines.append('## Status')
    lines.append('')
    lines.append(f"- ready_for_hook_layer_pilot_patch: `{payload['ready_for_hook_layer_pilot_patch']}`")
    lines.append('- No system file modifications performed by this preview.')
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write-out', default=None)
    args = parser.parse_args()
    payload = build_dry_run()
    rendered = render_preview(payload)
    if args.write_out:
        Path(args.write_out).write_text(rendered, encoding='utf-8')
    print(rendered)


if __name__ == '__main__':
    main()
