#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'scripts'


def run(cmd):
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def main():
    task = '按 Governor 处理：帮我做 GitHub 源码深度分析并交付飞书文档'

    compiled = run(['python3', str(SCRIPTS / 'feishu_question_compiler.py'), '--task', task])
    assert compiled['structured_questioning_required'] is True, compiled
    assert len(compiled['questions']) >= 5, compiled
    assert compiled['questions'][0]['options'] == [], compiled

    verifier = run([
        'python3', str(SCRIPTS / 'verifier_delegation_runner.py'),
        '--task', task,
        '--artifact-summary', '已有初版文档链接与测试结果'
    ])
    assert verifier['verifier_mode'] == 'separated_verifier', verifier
    assert 'delivery' in verifier['acceptance_levels'], verifier
    assert verifier['artifact_summary'] == '已有初版文档链接与测试结果', verifier

    with tempfile.TemporaryDirectory() as td:
        ledger = Path(td) / 'execution-ledger.jsonl'
        ledger.write_text('\n'.join([
            json.dumps({
                'task_id': 'a1',
                'input_hash': 'h1',
                'task_type': 'research_delivery',
                'timestamp': '2026-04-21T06:30:00+08:00',
                'notes': 'verified delivered',
                'context_snip_candidate': True,
                'verified': True,
                'delivered': True
            }, ensure_ascii=False),
            json.dumps({
                'task_id': 'a2',
                'input_hash': 'h2',
                'task_type': 'doc_delivery',
                'timestamp': '2026-04-21T06:31:00+08:00',
                'notes': 'candidate only',
                'context_snip_candidate': True,
                'verified': False,
                'delivered': False
            }, ensure_ascii=False),
            json.dumps({
                'task_id': 'a3',
                'input_hash': 'h3',
                'task_type': 'ops_change',
                'timestamp': '2026-04-21T06:32:00+08:00',
                'notes': 'not candidate',
                'context_snip_candidate': False,
                'verified': True,
                'delivered': True
            }, ensure_ascii=False)
        ]) + '\n', encoding='utf-8')

        batch = run([
            'python3', str(SCRIPTS / 'snip_batch_runner.py'),
            '--ledger', str(ledger),
            '--limit', '10'
        ])
        assert batch['batch_size'] == 2, batch
        assert batch['items'][0]['safe_to_snip'] is True, batch
        assert batch['items'][1]['safe_to_snip'] is False, batch

    print(json.dumps({'ok': True, 'compiled': compiled, 'verifier': verifier, 'batch': batch}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
