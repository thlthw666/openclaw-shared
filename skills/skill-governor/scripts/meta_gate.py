#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / 'templates'


def load_templates():
    templates = []
    for path in sorted(TEMPLATES.glob('*.yaml')):
        data = {'_path': str(path)}
        for line in path.read_text(encoding='utf-8').splitlines():
            if ':' not in line:
                continue
            k, v = line.split(':', 1)
            k = k.strip()
            v = v.strip()
            if v.startswith('[') and v.endswith(']'):
                items = [x.strip() for x in v[1:-1].split(',') if x.strip()]
                data[k] = items
            else:
                data[k] = v
        templates.append(data)
    return templates


def has_plan_signals(text: str) -> bool:
    required = ['目标', '完成标准', '约束']
    lowered = text.lower()
    return all(token in text for token in required) or all(token in lowered for token in ['goal', 'success', 'constraint'])


def build_structured_question_pack(text: str, template_id: str | None = None):
    return [
        {
            'id': 'goal',
            'header': '目标',
            'question': '这次要交付的最终结果是什么？一句话说清。',
            'why': '防止先做后猜，先锁定完成口径。'
        },
        {
            'id': 'context',
            'header': '上下文',
            'question': '当前对象/系统/仓库/文档的背景是什么？我应该基于哪个现状继续？',
            'why': '减少误入错误环境或错版本。'
        },
        {
            'id': 'variants',
            'header': '变体',
            'question': '这次是否有明确不要碰的范围、保留项或必须兼容的变体？',
            'why': '避免正确实现错对象。'
        },
        {
            'id': 'divergence',
            'header': '发散度',
            'question': '你要我自由发挥到什么程度：严格按现状修补，还是允许我重构/重组路径？',
            'why': '控制探索半径。'
        },
        {
            'id': 'authority',
            'header': '授权',
            'question': '我能直接做哪些动作：改代码、改配置、写文档、发消息、重启、提交 git？',
            'why': '把执行边界前置。'
        },
        {
            'id': 'acceptance',
            'header': '验收',
            'question': '你认定“做完”的标准是什么？需要哪些证据：测试、链接、截图、提交、日志？',
            'why': '把完成口径显式化。'
        }
    ]


def classify(text: str):
    lowered = text.lower()
    high_risk_patterns = [r'\bdelete\b', r'\brm\b', '删除', '覆盖', '修改配置', '改模型', '改绑定', '重启', 'deploy', '部署']
    if any(re.search(p, lowered) for p in high_risk_patterns if p.startswith('\\b')) or any(s in text for s in ['删除', '覆盖', '修改配置', '改模型', '改绑定', '重启', '部署']):
        return {
            'mode': 'guarded',
            'risk_level': 'high',
            'reflection_required': True,
            'reason': '命中高风险写操作或配置变更信号',
            'plan_required': True,
            'plan_present': has_plan_signals(text),
            'verification_required': True,
            'acceptance_level': 'execution+delivery',
            'structured_questioning_required': True,
            'structured_question_pack': build_structured_question_pack(text),
            'questioning_policy': 'ask_before_execute'
        }

    templates = load_templates()
    hits = []
    for tpl in templates:
        score = 0
        for trig in tpl.get('triggers', []):
            if (trig and trig.lower() in lowered) or trig in text:
                score += 1
        if score:
            hits.append((score, tpl))
    if hits:
        hits.sort(key=lambda x: x[0], reverse=True)
        best = hits[0][1]
        complex_task = hits[0][0] >= 2 or len(best.get('candidate_skills', [])) > 1
        if complex_task:
            plan_present = has_plan_signals(text)
            return {
                'mode': 'algorithmic',
                'risk_level': 'medium',
                'reflection_required': True,
                'reason': f"命中模板 {best.get('id')}，需要结构化调度",
                'candidate_template': best.get('id'),
                'plan_required': True,
                'plan_present': plan_present,
                'verification_required': True,
                'acceptance_level': 'execution+delivery',
                'structured_questioning_required': not plan_present,
                'structured_question_pack': build_structured_question_pack(text, best.get('id')),
                'questioning_policy': 'ask_before_execute' if not plan_present else 'confirm_then_execute'
            }

    return {
        'mode': 'autonomous',
        'risk_level': 'low',
        'reflection_required': False,
        'reason': '单点低风险任务，保持自动直达',
        'plan_required': False,
        'plan_present': False,
        'verification_required': False,
        'acceptance_level': 'execution',
        'structured_questioning_required': False,
        'structured_question_pack': [],
        'questioning_policy': 'direct_execute'
    }


if __name__ == '__main__':
    text = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read()
    print(json.dumps(classify(text), ensure_ascii=False, indent=2))
