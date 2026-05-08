#!/usr/bin/env python3
"""
自动勾选器：Meta-Harness-lite 总工单
根据 execution-ledger.jsonl 中的 planned/verified/delivered/success 状态自动更新清单
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TASK_PATH = ROOT / 'tasks' / 'meta-harness-lite-master-task.json'
CHECKLIST_PATH = ROOT / 'tasks' / 'meta-harness-lite-master-checklist.md'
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
    for wo in master['workorders']:
        if workorder_done(rows, wo['id']):
            wo['status'] = 'done'
    TASK_PATH.write_text(json.dumps(master, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def update_checklist(master):
    lines = []
    lines.append('# Meta-Harness-lite / Harness Experiment Layer 总工单自动勾选清单\n')
    lines.append('**总工单目标：** 借鉴 Meta-Harness 的工程方法，建立 Governor 的 Harness Experiment Layer，但不做"自动改生产配置"，只在安全边界内允许自动优化。\n')
    lines.append('**自动勾选规则：** 当 execution-ledger.jsonl 中出现对应 workorder_id 且 `planned=true, verified=true, delivered=true, success=true` 时，自动打勾。\n')
    lines.append('---\n')

    buckets = {}
    for wo in master['workorders']:
        bucket = wo['bucket']
        if bucket not in buckets:
            buckets[bucket] = []
        buckets[bucket].append(wo)

    bucket_order = ['立刻做', '本周做', '本月做']
    for bucket in bucket_order:
        if bucket not in buckets:
            continue
        lines.append(f'\n## {bucket}（{len(buckets[bucket])}项）\n')
        for wo in buckets[bucket]:
            done = (wo['status'] == 'done')
            checkbox = render_checkbox(done)
            lines.append(f"- {checkbox} **{wo['id']}** - {wo['title']}\n")

    total = len(master['workorders'])
    done_count = sum(1 for wo in master['workorders'] if wo['status'] == 'done')
    lines.append(f'\n---\n\n**总进度：** {done_count}/{total} 已完成\n')
    lines.append(f'\n**最后更新：** 2026-04-20 21:57 GMT+8\n')

    CHECKLIST_PATH.write_text(''.join(lines), encoding='utf-8')


def main():
    master = load_master()
    rows = load_ledger_rows()
    update_master(master, rows)
    update_checklist(master)
    print(f'✓ Meta-Harness-lite 总工单清单已同步')


if __name__ == '__main__':
    main()
