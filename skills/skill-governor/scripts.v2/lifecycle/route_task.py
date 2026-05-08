#!/usr/bin/env python3
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / 'templates'


def parse_yaml_like(path: Path):
    data = {}
    for line in path.read_text(encoding='utf-8').splitlines():
        if ':' not in line:
            continue
        k, v = line.split(':', 1)
        k = k.strip()
        v = v.strip()
        if v.startswith('[') and v.endswith(']'):
            data[k] = [x.strip() for x in v[1:-1].split(',') if x.strip()]
        else:
            data[k] = v
    return data


def build_structured_question_pack(text: str):
    return [
        '目标：最终要交付什么？',
        '上下文：基于哪个对象/版本/现状继续？',
        '边界：哪些不能碰，哪些必须保留？',
        '授权：允许我直接改代码/配置/文档/重启/提交到什么程度？',
        '验收：什么证据算完成？测试/链接/日志/提交各要不要？'
    ]


def route(text: str):
    lowered = text.lower()
    scored = []
    for path in sorted(TEMPLATES.glob('*.yaml')):
        tpl = parse_yaml_like(path)
        score = 0
        for trig in tpl.get('triggers', []):
            if trig and (trig.lower() in lowered or trig in text):
                score += 1
        if score:
            scored.append((score, tpl))
    scored.sort(key=lambda x: x[0], reverse=True)
    if not scored:
        return {
            'template': None,
            'goal': text,
            'success_criteria': ['完成用户目标'],
            'failure_conditions': ['未完成目标'],
            'candidate_skills': [],
            'recommended_path': ['澄清后执行'],
            'checkpoints': ['澄清目标', '执行', '收口'],
            'verification_steps': ['确认目标完成'],
            'acceptance_levels': ['execution'],
            'structured_question_pack': build_structured_question_pack(text),
            'verifier_mode': 'separated_verifier',
            'snip_strategy': 'mark_after_checkpoint'
        }
    best = scored[0][1]
    return {
        'template': best.get('id'),
        'goal': text,
        'success_criteria': best.get('success_criteria', []),
        'failure_conditions': best.get('failure_conditions', []),
        'candidate_skills': best.get('candidate_skills', []),
        'recommended_path': [
            '先定义 success criteria',
            '先补结构化提问包，缺关键输入不盲做',
            '按模板候选技能执行',
            '主执行完成后交给 verifier runner 验收',
            '记录结果到 execution ledger，并标记可 snip 片段',
            '闭环后进入 reflect'
        ],
        'checkpoints': [
            'goal confirmed',
            'checkpoint 1: structured questioning complete',
            'checkpoint 2: first usable output',
            'checkpoint 3: verifier acceptance complete',
            'checkpoint 4: delivery complete'
        ],
        'verification_steps': [
            '验证 success_criteria 是否满足',
            '验证 evidence / 输出 / 链接 / 文件是否真实可用',
            '由独立 verifier runner 判定 accepted / followup / fail',
            '验证 deliverable 是否已送达'
        ],
        'acceptance_levels': ['execution', 'verifier', 'delivery'],
        'structured_question_pack': build_structured_question_pack(text),
        'verifier_mode': 'separated_verifier',
        'snip_strategy': 'mark_after_checkpoint'
    }


if __name__ == '__main__':
    text = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read()
    print(json.dumps(route(text), ensure_ascii=False, indent=2))
