#!/usr/bin/env python3
import argparse
import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from meta_gate import classify
from route_task import route

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / 'data'


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat()


def input_hash(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


def run_shadow(text: str, config_epoch: str = 'epoch-unknown'):
    gate = classify(text)
    route_result = route(text) if gate.get('mode') in {'algorithmic', 'guarded'} else None
    stable_input_hash = input_hash(text)
    return {
        'timestamp': now_iso(),
        'input': text,
        'input_hash': stable_input_hash,
        'run_id': f"shadow-{uuid.uuid4().hex[:12]}",
        'task_id': stable_input_hash,
        'shadow_mode': True,
        'config_epoch': config_epoch,
        'gate': gate,
        'route': route_result,
        'note': 'Shadow Mode 只做并行判断，不接管当前自动技能模式。'
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('text', nargs='?', help='task text')
    parser.add_argument('--record', action='store_true', help='append result to shadow-decisions.jsonl')
    parser.add_argument('--config-epoch', default='epoch-unknown')
    parser.add_argument('--data-dir', default=str(DEFAULT_DATA), help='override data dir for testing or stress runs')
    args = parser.parse_args()
    text = args.text if args.text is not None else __import__('sys').stdin.read()
    result = run_shadow(text, config_epoch=args.config_epoch)
    if args.record:
        out = Path(args.data_dir).resolve() / 'shadow-decisions.jsonl'
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open('a', encoding='utf-8') as f:
            f.write(json.dumps(result, ensure_ascii=False) + '\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
