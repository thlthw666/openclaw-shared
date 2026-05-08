#!/usr/bin/env python3
import argparse
import hashlib
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / 'data'


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat()


def stable_hash(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


def infer_context_snip_candidate(payload: dict) -> bool:
    if payload.get('context_snip_candidate') is not None:
        return bool(payload.get('context_snip_candidate'))
    if payload.get('success') and payload.get('phase_count', 1) >= 3:
        return True
    if payload.get('verified') and payload.get('delivered'):
        return True
    return False


def record(payload, data_dir: Path):
    ledger = data_dir / 'execution-ledger.jsonl'
    payload.setdefault('timestamp', now_iso())
    if payload.get('source_input_hash') and not payload.get('input_hash'):
        payload['input_hash'] = payload['source_input_hash']
    if payload.get('source_input') and not payload.get('input_hash'):
        payload['input_hash'] = stable_hash(str(payload['source_input']))
    payload.setdefault('run_id', f"gov-{uuid.uuid4().hex[:12]}")
    payload.setdefault('task_id', payload.get('input_hash') or payload['run_id'])
    payload.setdefault('result_class', 'live' if payload.get('success') else 'failure')
    payload.setdefault('config_epoch', 'epoch-unknown')
    payload.setdefault('stale_session', False)
    payload.setdefault('planned', False)
    payload.setdefault('verified', False)
    payload.setdefault('delivered', False)
    payload.setdefault('phase_count', 1)
    payload.setdefault('verifier_mode', 'self_check')
    payload.setdefault('context_snip_candidate', infer_context_snip_candidate(payload))
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open('a', encoding='utf-8') as f:
        f.write(json.dumps(payload, ensure_ascii=False) + '\n')
    return payload


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('payload', nargs='?', help='JSON payload string; reads stdin when omitted')
    parser.add_argument('--data-dir', default=str(DEFAULT_DATA), help='override data dir for testing or stress runs')
    args = parser.parse_args()
    raw = args.payload if args.payload is not None else sys.stdin.read()
    payload = json.loads(raw)
    result = record(payload, Path(args.data_dir).resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
