#!/usr/bin/env python3
import argparse
import json
import hashlib
from pathlib import Path

from meta_gate import classify
from route_task import route
from governor_preexec_bridge import build_bridge_payload
from governor_exec_adapter import run_proxy
from record_execution import record

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / 'data'


def stable_hash(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


def infer_result_class(task_text: str, route_result: dict, gate: dict):
    lowered = (task_text or '').lower()
    notes = []
    result_class = 'live'
    if 'replay_only' in lowered or '复盘' in task_text or '回放' in task_text:
        result_class = 'replay'
        notes.append('result_class=replay')
    elif route_result.get('template') == 'autonomous_task' or gate.get('mode') == 'autonomous':
        result_class = 'retrospective'
        notes.append('result_class=retrospective')
    return result_class, notes


def run_chain(task_text: str, command: str, cwd: str | None, data_dir: Path, success: bool = True, config_epoch: str = 'epoch-unknown', stale_session: bool = False):
    gate = classify(task_text)
    route_result = route(task_text) if gate.get('mode') in {'algorithmic', 'guarded'} else {
        'template': None,
        'goal': task_text,
        'candidate_skills': [],
        'acceptance_levels': ['execution'],
    }
    bridge = build_bridge_payload(command, cwd)
    raw_exec = run_proxy(command, cwd)

    context_mode = bridge.get('bridge_decision')
    final_context = bridge.get('selected_context') if context_mode == 'compressed_context' else raw_exec.get('raw_text')
    downstream_packet = {
        'task_text': task_text,
        'template': route_result.get('template') or 'autonomous_task',
        'context_mode': context_mode,
        'selected_context': final_context,
        'context_tokens_est': bridge.get('compressed_tokens_est') if context_mode == 'compressed_context' else raw_exec.get('raw_tokens_est'),
        'source_command': command,
        'candidate_skills': route_result.get('candidate_skills') or [],
    }

    result_class, class_notes = infer_result_class(task_text, route_result, gate)
    input_hash = stable_hash(task_text)
    planned_flag = gate.get('plan_required', False)
    if (route_result.get('template') or 'autonomous_task') == 'autonomous_task' and not planned_flag:
        planned_flag = True
    notes = [
        f"bridge_decision={bridge['bridge_decision']}",
        f"mode={bridge.get('mode')}",
        f"savings={bridge.get('savings_rate_est')}",
        *class_notes,
    ]
    if stale_session:
        notes.append('stale_session=true')

    delivered_flag = gate.get('acceptance_level') == 'execution+delivery' and success
    if (route_result.get('template') or 'autonomous_task') == 'autonomous_task' and success:
        delivered_flag = True

    payload = {
        'task_type': route_result.get('template') or 'autonomous_task',
        'selected_template': route_result.get('template') or 'autonomous_task',
        'selected_skills': route_result.get('candidate_skills') or [],
        'success': success,
        'planned': planned_flag,
        'verified': success,
        'delivered': delivered_flag,
        'phase_count': 4,
        'source_input': task_text,
        'source_input_hash': input_hash,
        'task_id': input_hash,
        'result_class': result_class,
        'config_epoch': config_epoch,
        'stale_session': stale_session,
        'notes': '; '.join(notes),
        'bridge_decision': bridge['bridge_decision'],
        'bridge_mode': bridge.get('mode'),
        'bridge_savings_rate_est': bridge.get('savings_rate_est'),
        'downstream_context_mode': context_mode,
        'downstream_context_tokens_est': downstream_packet['context_tokens_est'],
    }
    ledger_row = record(payload, data_dir)

    return {
        'task_text': task_text,
        'command': command,
        'cwd': cwd or '.',
        'gate': gate,
        'route': route_result,
        'bridge': bridge,
        'raw_exec': {
            'mode': raw_exec.get('mode'),
            'raw_tokens_est': raw_exec.get('raw_tokens_est'),
            'compressed_tokens_est': raw_exec.get('compressed_tokens_est'),
            'savings_rate_est': raw_exec.get('savings_rate_est'),
        },
        'final_context': final_context,
        'context_mode': context_mode,
        'downstream_packet': downstream_packet,
        'ledger_row': ledger_row,
        'note': 'Governor execution chain runner: gate -> route -> pre-exec bridge -> downstream packet -> ledger.'
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--task', required=True)
    parser.add_argument('--command', required=True)
    parser.add_argument('--cwd', default='.')
    parser.add_argument('--data-dir', default=str(DEFAULT_DATA))
    parser.add_argument('--config-epoch', default='epoch-unknown')
    parser.add_argument('--stale-session', action='store_true')
    parser.add_argument('--success', action='store_true')
    parser.add_argument('--write-out', default=None)
    args = parser.parse_args()

    result = run_chain(
        args.task,
        args.command,
        args.cwd,
        Path(args.data_dir).resolve(),
        success=args.success,
        config_epoch=args.config_epoch,
        stale_session=args.stale_session,
    )
    if args.write_out:
        Path(args.write_out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
