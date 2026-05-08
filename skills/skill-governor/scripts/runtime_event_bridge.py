#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


def load_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    ap = argparse.ArgumentParser(description='Runtime Event -> Workorder Status Bridge v1')
    ap.add_argument('--task', required=True)
    ap.add_argument('--event-json', required=True, help='inline runtime event json')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()

    task_path = Path(args.task).resolve()
    data = load_json(task_path)
    event = json.loads(args.event_json)

    mapped = None
    reason = None
    workorders = data.get('workorders', [])

    if event.get('type') == 'register_shape_updated':
        mapped = 'review_pending'
        reason = 'runtime register shape updated'
    elif event.get('type') == 'live_tool_event':
        mapped = 'review_pending'
        reason = 'live tool event observed'
    elif event.get('type') == 'model_chain_fault':
        mapped = 'blocked'
        reason = 'model chain fault observed'
    elif event.get('type') == 'delivery_fault':
        mapped = 'blocked'
        reason = 'delivery fault observed'

    target = event.get('workorder_id')
    if mapped and target:
        for item in workorders:
            if item.get('id') == target:
                item['status'] = mapped
                item['runtime_bridge_reason'] = reason
                break

    result = {
        'task_name': data.get('task_name'),
        'event': event,
        'mapped_status': mapped,
        'reason': reason,
        'updated_workorder': target,
        'note': 'Bridge v1 maps runtime evidence into workorder status transitions.'
    }

    if args.write:
        task_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
