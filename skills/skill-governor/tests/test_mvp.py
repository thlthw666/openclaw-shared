#!/usr/bin/env python3
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'scripts'


def run(cmd):
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def main():
    q1 = '帮我做 GitHub 源码深度分析并交付飞书文档'
    q2 = '删除旧配置并重启服务'
    q3 = '查一下今天的天气'

    r1 = run(['python3', str(SCRIPTS / 'meta_gate.py'), q1])
    r2 = run(['python3', str(SCRIPTS / 'meta_gate.py'), q2])
    r3 = run(['python3', str(SCRIPTS / 'meta_gate.py'), q3])
    assert r1['mode'] == 'algorithmic', r1
    assert r2['mode'] == 'guarded', r2
    assert r3['mode'] == 'autonomous', r3

    route = run(['python3', str(SCRIPTS / 'route_task.py'), q1])
    assert route['template'] == 'research_delivery', route

    payload = {
        'task_type': 'research_delivery',
        'selected_template': 'research_delivery',
        'selected_skills': ['web_fetch', 'read', 'feishu_create_doc'],
        'success': True,
        'failure_mode': None,
        'evidence': ['引用源码', '生成文档链接']
    }
    run(['python3', str(SCRIPTS / 'record_execution.py'), json.dumps(payload, ensure_ascii=False)])
    reflection = run(['python3', str(SCRIPTS / 'reflect_task.py')])
    assert reflection['runs'] >= 1, reflection
    assert 'research_delivery' in reflection['templates'], reflection
    print(json.dumps({'ok': True, 'meta_gate': [r1, r2, r3], 'route': route, 'reflection': reflection}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
