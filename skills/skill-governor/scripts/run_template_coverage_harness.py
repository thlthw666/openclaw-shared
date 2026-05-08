#!/usr/bin/env python3
import argparse
import json
from collections import Counter
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'scripts'
TEMPLATES = ROOT / 'templates'

EXAMPLES = {
    'incident_diagnosis': [
        'OpenClaw gateway restart 失败，18789 端口占用，帮我排障',
        '现在机器人卡住了，怀疑是 provider 401，帮我定位根因',
        '这个会话总是 timeout，继续查日志直到给我根因',
        '插件改了但运行态没生效，帮我判断是不是热重载问题',
        'SIGUSR1 后 register 变了但 hook 行为没变，帮我排障'
    ],
    'doc_delivery': [
        '把这次排障写成飞书复盘文档',
        '整理一份总结报告并给我飞书链接',
        '把这轮结果更新进已有飞书文档',
        '输出一个结构化复盘，包含问题根因修复验证',
        '把这份分析交付成可读文档'
    ],
    'workflow_structuring': [
        '给我一个分阶段推进路线图',
        '把这个方案拆成可执行工作流',
        '帮我设计一版工程实施路径和验收标准',
        '把复杂任务拆成 goal checkpoint 和 delivery',
        '做一个结构化方案，明确先后顺序和边界'
    ],
    'bitable_design': [
        '帮我设计一个多维表格来跟踪技能演进',
        '做一张 bitable 管理 token 报告和模板统计',
        '设计字段和视图，做一个 governor 数据表',
        '我要一个数据表来管理技能工单和状态',
        '帮我规划 bitable 表结构，后续还要扩展'
    ],
}


def call_json(script: Path, text: str):
    out = subprocess.check_output(['python3', str(script), text], text=True)
    return json.loads(out)


def main():
    ap = argparse.ArgumentParser(description='Run template coverage harness for Governor Level A.')
    ap.add_argument('--output', default=str(ROOT / 'data' / 'template-coverage-fixtures.json'))
    args = ap.parse_args()

    meta_gate = SCRIPTS / 'meta_gate.py'
    route_task = SCRIPTS / 'route_task.py'
    matrix = []
    counts = Counter()
    matched = Counter()

    for template, prompts in EXAMPLES.items():
        for prompt in prompts:
            gate = call_json(meta_gate, prompt)
            route = call_json(route_task, prompt)
            routed = route.get('template')
            ok = routed == template
            counts[template] += 1
            if ok:
                matched[template] += 1
            matrix.append({
                'expected_template': template,
                'prompt': prompt,
                'gate': gate,
                'route': route,
                'matched': ok,
            })

    summary = {
        'coverage_version': 'level-a-template-harness-v1',
        'templates_under_test': sorted(EXAMPLES.keys()),
        'totals': {tpl: {'cases': counts[tpl], 'matched': matched[tpl], 'match_rate': round(matched[tpl] / counts[tpl], 4)} for tpl in counts},
        'matrix': matrix,
    }
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
