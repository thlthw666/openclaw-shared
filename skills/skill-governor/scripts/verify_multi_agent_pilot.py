#!/usr/bin/env python3
import argparse
import json
from datetime import datetime
from pathlib import Path

LOG = Path('/root/.openclaw/logs/rtk-governor-pilot.jsonl')


def parse_ts(v: str):
    try:
        return datetime.fromisoformat(v.replace('Z', '+00:00'))
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description='Verify WK1 multi-agent pilot rollout evidence.')
    ap.add_argument('--since', default='2026-04-19T23:41:00Z')
    args = ap.parse_args()
    since = parse_ts(args.since)
    rows = []
    for line in LOG.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        ts = parse_ts(obj.get('ts', ''))
        if since and ts and ts < since:
            continue
        rows.append(obj)

    target_agents = ['tech-explorer-agent', 'writer-agent', 'stock-analyst-agent']
    registers = [r for r in rows if r.get('event') == 'register']
    matching_registers = [
        r for r in registers
        if all(a in (r.get('agentAllow') or []) for a in target_agents)
    ]

    agent_events = {}
    for agent in ['writer-agent', 'stock-analyst-agent']:
        evs = [
            r for r in rows
            if r.get('agentId') == agent and r.get('event') in {
                'before_tool_call', 'tool_result_persist_applied', 'tool_result_persist_bypassed', 'tool_result_persist_skipped'
            }
        ]
        agent_events[agent] = evs[-6:]

    result = {
        'since': args.since,
        'matching_register_count': len(matching_registers),
        'latest_matching_register': matching_registers[-1] if matching_registers else None,
        'writer_event_count': len(agent_events['writer-agent']),
        'stock_event_count': len(agent_events['stock-analyst-agent']),
        'writer_events': agent_events['writer-agent'],
        'stock_events': agent_events['stock-analyst-agent'],
        'ok': bool(matching_registers and agent_events['writer-agent'] and agent_events['stock-analyst-agent']),
        'note': 'WK1 passes when multi-agent register shape is live and at least one pilot-observed tool event exists for writer-agent and stock-analyst-agent.'
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
