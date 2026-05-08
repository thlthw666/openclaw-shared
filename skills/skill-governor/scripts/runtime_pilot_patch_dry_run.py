#!/usr/bin/env python3
import argparse
import json
from datetime import datetime
from pathlib import Path

from runtime_pilot_patch_helper import build_manifest, DEFAULT_RUNTIME, FEATURE_FLAGS


def now_tag():
    return datetime.now().strftime('%Y%m%d-%H%M%S')


def backup_suggestion(path: Path) -> str:
    return f"{path}.bak-{now_tag()}"


def build_patch_preview(runtime_path: Path):
    manifest = build_manifest(runtime_path)
    anchor_map = {item['name']: item for item in manifest.get('anchors', []) if item and item.get('line') is not None}
    ready = manifest.get('ready_for_pilot_patch', False)

    preview = {
        'dry_run': True,
        'runtime_path': str(runtime_path),
        'ready_for_pilot_patch': ready,
        'backup_required': True,
        'backup_suggested_path': backup_suggestion(runtime_path),
        'feature_flags': FEATURE_FLAGS,
        'target_scope': {
            'agent_allow': 'tech-explorer-agent',
            'command_allow': ['find', 'read', 'web_fetch'],
            'fail_open': True,
        },
        'insertion_plan': [
            {
                'stage': 'pilot_gate',
                'anchor': anchor_map.get('runPreparedReply_start'),
                'purpose': 'Check feature flags and current agent/session before any shim invocation.',
            },
            {
                'stage': 'shim_invocation',
                'anchor': anchor_map.get('applySessionHints_call'),
                'purpose': 'After session hints are applied, call governor_runtime_shim only for allowed agent/command families.',
            },
            {
                'stage': 'prompt_or_context_swap',
                'anchor': anchor_map.get('reply_prompt_rebuild'),
                'purpose': 'Swap downstream prompt/context source to shim-selected selected_context when bridge_decision=compressed_context; otherwise keep raw path.',
            },
            {
                'stage': 'delivery_context_meta_passthrough',
                'anchor': anchor_map.get('delivery_context_import'),
                'purpose': 'Preserve runtime delivery context while attaching bridge/downstream metadata for observability.',
            },
        ],
        'fail_open_behavior': [
            'If shim file missing -> keep original runtime path',
            'If shim exits non-zero -> keep original runtime path',
            'If shim packet schema invalid -> keep original runtime path',
            'If feature flags disabled -> keep original runtime path',
        ],
        'apply_blockers': [] if ready else ['Missing required anchors in installed runtime bundle'],
        'next_step': 'If dry-run accepted, generate preview patch text or apply fail-open single-agent pilot patch.'
    }
    return {'manifest': manifest, 'preview': preview}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--runtime', default=str(DEFAULT_RUNTIME))
    parser.add_argument('--write-out', default=None)
    args = parser.parse_args()

    runtime_path = Path(args.runtime)
    if not runtime_path.exists():
        result = {
            'manifest': {'runtime_path': str(runtime_path), 'exists': False, 'anchors': []},
            'preview': {'dry_run': True, 'ready_for_pilot_patch': False, 'apply_blockers': ['Runtime file missing']}
        }
    else:
        result = build_patch_preview(runtime_path)

    if args.write_out:
        Path(args.write_out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
