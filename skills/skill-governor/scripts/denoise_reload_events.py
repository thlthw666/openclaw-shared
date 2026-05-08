#!/usr/bin/env python3
import argparse
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

PILOT_LOG = Path('/root/.openclaw/logs/rtk-governor-pilot.jsonl')
GATEWAY_LOG = Path('/root/.openclaw/gateway-supervisor/gateway-runtime.log')


def parse_ts(v: str):
    try:
        return datetime.fromisoformat(v.replace('Z', '+00:00'))
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description='Denoise Governor register/reload signals.')
    ap.add_argument('--since', default='2026-04-19T23:41:00Z')
    ap.add_argument('--output', default='')
    args = ap.parse_args()
    since = parse_ts(args.since)

    pilot_rows = []
    if PILOT_LOG.exists():
        for line in PILOT_LOG.read_text(encoding='utf-8').splitlines():
            try:
                obj = json.loads(line)
            except Exception:
                continue
            ts = parse_ts(obj.get('ts', ''))
            if since and ts and ts < since:
                continue
            pilot_rows.append(obj)

    registers = [r for r in pilot_rows if r.get('event') == 'register']
    register_groups = Counter()
    for r in registers:
        key = json.dumps({
            'build': r.get('build'),
            'agentAllow': r.get('agentAllow'),
            'commandAllow': r.get('commandAllow'),
        }, ensure_ascii=False, sort_keys=True)
        register_groups[key] += 1

    gateway_lines = []
    if GATEWAY_LOG.exists():
        for line in GATEWAY_LOG.read_text(encoding='utf-8').splitlines():
            if '2026-04-20T07:41' in line or '2026-04-20T07:45' in line or 'signal SIGUSR1 received' in line or 'config change' in line or 'gateway restart' in line or 'reload' in line:
                gateway_lines.append(line)

    result = {
        'since': args.since,
        'register_count': len(registers),
        'register_distinct_config_shapes': len(register_groups),
        'register_group_counts': [
            {'shape': json.loads(k), 'count': v} for k, v in register_groups.items()
        ],
        'latest_register': registers[-1] if registers else None,
        'signal_markers': gateway_lines[-30:],
        'classification': {
            'has_config_shape_change': len(register_groups) > 1,
            'has_sigusr1_reload': any('SIGUSR1 received' in line for line in gateway_lines),
            'has_deferred_restart_notice': any('deferring until' in line for line in gateway_lines),
            'note': 'Use distinct register config shapes + gateway reload markers to separate duplicate register noise from true pilot config transitions.'
        }
    }

    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(text, encoding='utf-8')
        print(args.output)
    else:
        print(text)


if __name__ == '__main__':
    main()
