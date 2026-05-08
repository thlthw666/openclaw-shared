#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


def load_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def dependency_satisfied(item, status_map):
    deps = item.get('dependencies') or []
    return all(status_map.get(dep) == 'done' for dep in deps)


def should_be_ready(item, status_map):
    status = item.get('status')
    if status not in {'todo', 'blocked'}:
        return False
    if not dependency_satisfied(item, status_map):
        return False
    return True


def main():
    ap = argparse.ArgumentParser(description='Governor Auto-Advance prototype.')
    ap.add_argument('--task', required=True, help='path to governor master task json')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()

    path = Path(args.task).resolve()
    data = load_json(path)
    workorders = data.get('workorders', [])
    status_map = {item['id']: item.get('status', 'todo') for item in workorders}

    ready = []
    for item in workorders:
        if should_be_ready(item, status_map):
            ready.append(item['id'])
            item['status'] = 'ready'

    selected = ready[0] if ready else None
    if selected:
        for item in workorders:
            if item['id'] == selected:
                item['status'] = 'in_progress'
                break

    result = {
        'task_name': data.get('task_name'),
        'ready_candidates': ready,
        'selected_next': selected,
        'note': 'Auto-Advance v1 currently uses dependency-only readiness and picks the first ready workorder.'
    }

    if args.write:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
