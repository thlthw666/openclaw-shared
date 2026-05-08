#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TASK_PATH = ROOT / 'tasks' / 'context7-model-gateway-master-task.json'
CHECKLIST_PATH = ROOT / 'tasks' / 'context7-model-gateway-master-checklist.md'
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
        blob = ' | '.join([
            str(row.get('notes', '')),
            str(row.get('source_input', '')),
            str(row.get('task_type', '')),
            str(row.get('selected_template', '')),
        ])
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
        '# Context7 MCP 安装 + OpenClaw 模型管理与 Gateway 固化总工单',
        '',
        '> 真正的完成口径：`planned=true && verified=true && delivered=true`',
        '> 自动打勾来源：`skills/skill-governor/data/execution-ledger.jsonl`',
        '',
        '## Goal',
        '安装好 context7 MCP，阅读 OpenClaw 文档，重点梳理当前模型管理状态，并把 Gateway 重启/热重载思路沉淀成稳定方案与交付文档。',
        '',
        '## Success Criteria',
        f"{render_checkbox(True)} 主工单已建档",
        f"{render_checkbox(True)} workorders 已建档",
        f"{render_checkbox(True)} 自动勾选机制已上线",
        f"{render_checkbox('J1' in done_ids or any(item['status'] in {'in_progress', 'done'} and item['id'] == 'J1' for item in master['workorders']))} J1 已开工",
        f"{render_checkbox(len(done_ids) == len(master['workorders']))} 总工单全部完成",
        '',
        '## 立刻做',
    ]
    buckets = [('立刻做', ['J1', 'J2', 'J3']), ('本周做', ['K1', 'K2', 'K3'])]
    title_map = {item['id']: item['title'] for item in master['workorders']}
    first = True
    for bucket_name, ids in buckets:
        if not first:
            lines.extend(['', f'## {bucket_name}'])
        first = False
        for wid in ids:
            lines.append(f"{render_checkbox(wid in done_ids)} {wid} - {title_map[wid]}")
    CHECKLIST_PATH.write_text('\n'.join(lines) + '\n', encoding='utf-8')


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
