#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from runtime_pilot_patch_dry_run import build_patch_preview, DEFAULT_RUNTIME


def render_preview(result: dict) -> str:
    manifest = result['manifest']
    preview = result['preview']
    lines = []
    lines.append('# Runtime Pilot Patch Preview')
    lines.append('')
    lines.append(f'- Runtime: `{manifest.get("runtime_path")}`')
    lines.append(f'- SHA256: `{manifest.get("sha256")}`')
    lines.append(f'- Ready: `{preview.get("ready_for_pilot_patch")}`')
    lines.append('')
    lines.append('## Feature Flags')
    lines.append('')
    for k, v in (preview.get('feature_flags') or {}).items():
        lines.append(f'- `{k}={v}`')
    lines.append('')
    lines.append('## Insertion Plan')
    lines.append('')
    for item in preview.get('insertion_plan', []):
        anchor = item.get('anchor') or {}
        lines.append(f"### {item.get('stage')}")
        lines.append(f"- Anchor line: `{anchor.get('line')}`")
        lines.append(f"- Anchor excerpt: `{anchor.get('excerpt')}`")
        lines.append(f"- Purpose: {item.get('purpose')}")
        lines.append('')
    lines.append('## Pseudo Patch Logic')
    lines.append('')
    lines.append('```js')
    lines.append('// inside runPreparedReply / prompt rebuild path')
    lines.append('if (process.env.OPENCLAW_GOVERNOR_RTK_PILOT === "1") {')
    lines.append('  if (agentId === process.env.OPENCLAW_GOVERNOR_RTK_AGENT_ALLOW) {')
    lines.append('    if (commandFamilyAllowed(command)) {')
    lines.append('      const shim = await runGovernorRuntimeShim({...});')
    lines.append('      if (shim.ok) {')
    lines.append('        selectedContext = shim.packet.selected_context;')
    lines.append('        contextMode = shim.packet.context_mode;')
    lines.append('        attachLedgerFields(shim.packet.ledger_fields);')
    lines.append('      }')
    lines.append('      // fail-open: any error => keep original runtime path')
    lines.append('    }')
    lines.append('  }')
    lines.append('}')
    lines.append('```')
    lines.append('')
    lines.append('## Fail-open Rules')
    lines.append('')
    for rule in preview.get('fail_open_behavior', []):
        lines.append(f'- {rule}')
    lines.append('')
    lines.append('## Backup')
    lines.append('')
    lines.append(f'- Required: `{preview.get("backup_required")}`')
    lines.append(f'- Suggested path: `{preview.get("backup_suggested_path")}`')
    lines.append('')
    lines.append('## Status')
    lines.append('')
    blockers = preview.get('apply_blockers') or []
    if blockers:
        lines.append('- Apply blockers:')
        for b in blockers:
            lines.append(f'  - {b}')
    else:
        lines.append('- No apply blockers in current dry-run.')
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--runtime', default=str(DEFAULT_RUNTIME))
    parser.add_argument('--write-out', default=None)
    args = parser.parse_args()

    result = build_patch_preview(Path(args.runtime))
    rendered = render_preview(result)
    if args.write_out:
        Path(args.write_out).write_text(rendered, encoding='utf-8')
    print(rendered)


if __name__ == '__main__':
    main()
