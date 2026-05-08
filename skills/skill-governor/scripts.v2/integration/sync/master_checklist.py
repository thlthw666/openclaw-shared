#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TASK_PATH = ROOT / 'tasks' / 'governor-2.0-master-task.json'
CHECKLIST_PATH = ROOT / 'tasks' / 'governor-2.0-master-checklist.md'
LEDGER_PATH = ROOT / 'skills' / 'skill-governor' / 'data' / 'execution-ledger.jsonl'


def load_master():
    return json.loads(TASK_PATH.read_text(encoding='utf-8'))


def load_ledger_rows():
    if not LEDGER_PATH.exists():
        return []
    rows = []
    for line in LEDGER_PATH.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except Exception:
            continue
    return rows


def is_completed(row):
    return bool(row.get('planned') and row.get('verified') and row.get('delivered') and row.get('success'))


def workorder_done(rows, workorder_id):
    for row in reversed(rows):
        notes = str(row.get('notes', ''))
        source_input = str(row.get('source_input', ''))
        task_type = str(row.get('task_type', ''))
        selected_template = str(row.get('selected_template', ''))
        blob = ' | '.join([notes, source_input, task_type, selected_template])
        if workorder_id in blob and is_completed(row):
            return True
    return False


def render_checkbox(done):
    return '[x]' if done else '[ ]'


def update_master(master, rows):
    for item in master.get('workorders', []):
        item['status'] = 'done' if workorder_done(rows, item['id']) else item.get('status', 'todo')
    return master


def write_master(master):
    TASK_PATH.write_text(json.dumps(master, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def write_checklist(master):
    done_ids = {item['id'] for item in master['workorders'] if item['status'] == 'done'}
    lines = [
        '# Governor 2.0 十二项整体推进工单',
        '',
        '> 真正的完成口径：`planned=true && verified=true && delivered=true`',
        '> 自动打勾来源：`skills/skill-governor/data/execution-ledger.jsonl`',
        '',
        '## Goal',
        '把 Governor 2.0 的 12 项任务收为一个整体工单，持续推进，完成一项自动打勾，直到全部完成。',
        '',
        '## Success Criteria',
        f"{render_checkbox(True)} 主工单已建档",
        f"{render_checkbox(True)} 12 项 workorders 已建档",
        f"{render_checkbox(True)} 自动勾选机制已上线",
        f"{render_checkbox('IM1' in done_ids or any(item['status'] in {'in_progress', 'done'} and item['id'] == 'IM1' for item in master['workorders']))} IM1 已开工并完成验收",
        f"{render_checkbox(len(done_ids) == 12)} 12 项全部完成",
        '',
        '## 立刻做'
    ]
    buckets = [('立刻做', ['IM1', 'IM2', 'IM3', 'IM4']), ('本周做', ['WK1', 'WK2', 'WK3']), ('本月做', ['MO1', 'MO2', 'MO3', 'MO4', 'MO5'])]
    title_map = {item['id']: item['title'] for item in master['workorders']}
    first = True
    for bucket_name, ids in buckets:
        if not first:
            lines.extend(['', f'## {bucket_name}'])
        first = False
        for wid in ids:
            lines.append(f"{render_checkbox(wid in done_ids)} {wid} - {title_map[wid]}")
    lines.extend([
        '',
        '## Progress Notes',
        '- 状态来源优先级：execution-ledger > 本地任务文件 > 口头说明',
        '- 完成一项后，必须补 ledger closeout，否则不算完成',
        ''
    ])
    CHECKLIST_PATH.write_text('\n'.join(lines), encoding='utf-8')


def main():
    master = load_master()
    rows = load_ledger_rows()
    master = update_master(master, rows)
    write_master(master)
    write_checklist(master)
    done = [item['id'] for item in master['workorders'] if item['status'] == 'done']
    print(json.dumps({'done': done, 'done_count': len(done), 'total': len(master['workorders'])}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
