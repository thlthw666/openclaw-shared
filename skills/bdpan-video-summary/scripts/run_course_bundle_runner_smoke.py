#!/usr/bin/env python3
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / 'fixtures'
RUNNER = ROOT / 'scripts' / 'course_bundle_runner.py'


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f'command failed ({proc.returncode}): {" ".join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}')
    return json.loads(proc.stdout)


def main() -> int:
    temp_root = Path(tempfile.mkdtemp(prefix='bdpan-course-bundle-runner-smoke-'))
    output_dir = temp_root / 'out'
    tasks_dir = temp_root / 'tasks'
    tasks_dir.mkdir(parents=True, exist_ok=True)
    launcher_state_path = tasks_dir / 'subagent-launcher-state-course-bundle-smoke.json'
    progress_state_path = tasks_dir / 'subagent-progress-state-course-bundle-smoke.json'
    session_state_path = temp_root / 'SESSION-STATE.md'

    launcher_state_path.write_text(
        json.dumps(
            {
                'ok': True,
                'launcher_version': 'subagent-handoff-runner-v1',
                'selected_title': '@stock-analyst-agent: 桥接夹具（course bundle runner smoke）',
                'queue_path': str(tasks_dir / 'QUEUE.md'),
                'agent_id': 'stock-analyst-agent',
                'progress': {
                    'progress_version': 'subagent-progress-runner-v1',
                    'progress_state_path': str(progress_state_path),
                    'session_state_path': str(session_state_path),
                    'runner_command_template': 'python3 skills/orchestration-frontdoor/scripts/subagent_progress_runner.py --launcher-state <launcher-state> --milestone <milestone> --status in_progress --note <note> --write',
                },
                'handoff_packet': {
                    'title': '@stock-analyst-agent: 桥接夹具（course bundle runner smoke）',
                    'goal': 'Run the standard bdpan course bundle runner against stable result fixtures.',
                    'done': 'course bundle runner writes standard outputs and reports a final P4 milestone.',
                    'checkpoint': 'fixture load -> standard output files -> final bundle state',
                    'return_to_main': 'course bundle runner smoke ok',
                },
            },
            ensure_ascii=False,
            indent=2,
        ) + '\n',
        encoding='utf-8',
    )

    result = run_json(
        [
            sys.executable,
            str(RUNNER),
            '--bundle-title',
            '6-9课',
            '--result-json',
            str(FIXTURES / 'lesson_result_6-1.json'),
            '--result-json',
            str(FIXTURES / 'lesson_result_6-2.json'),
            '--bundle-summary-file',
            str(FIXTURES / 'bundle_summary_6x.md'),
            '--gap-note',
            'smoke: 支持后续继续追加课程。',
            '--output-dir',
            str(output_dir),
            '--launcher-state',
            str(launcher_state_path),
            '--progress-state',
            str(progress_state_path),
            '--session-state',
            str(session_state_path),
        ],
        cwd=temp_root,
    )

    if result.get('runner_version') != 'bdpan-course-bundle-runner-v1':
        raise RuntimeError(f'runner version drifted: {json.dumps(result, ensure_ascii=False, indent=2)}')
    if result.get('result_count') != 2:
        raise RuntimeError(f'expected 2 result files: {json.dumps(result, ensure_ascii=False, indent=2)}')
    if result.get('delivery', {}).get('template_name') != 'bdpan_course_bundle_v1':
        raise RuntimeError('bundle template name mismatch')

    bundle_markdown = Path(result['bundle_markdown_path']).read_text(encoding='utf-8')
    if '## 课程导航' not in bundle_markdown:
        raise RuntimeError('bundle markdown missing course navigation')
    if '### 第1讲｜6-1 认知升级与外挂大脑导论.mp4' not in bundle_markdown:
        raise RuntimeError('bundle markdown missing first lesson heading')

    if not progress_state_path.exists():
        raise RuntimeError('progress state was not written by course bundle runner')
    progress_state = json.loads(progress_state_path.read_text(encoding='utf-8'))
    current = progress_state.get('progress', {}).get('current_milestone')
    if current != 'P4：标准 runner 已完成 bundle 收口':
        raise RuntimeError(f'unexpected final milestone: {current}')

    session_state = session_state_path.read_text(encoding='utf-8')
    if 'P4：标准 runner 已完成 bundle 收口' not in session_state:
        raise RuntimeError('SESSION-STATE did not reflect final runner milestone')

    print(
        json.dumps(
            {
                'ok': True,
                'runner_version': result.get('runner_version'),
                'result_count': result.get('result_count'),
                'bundle_delivery_path': result.get('bundle_delivery_path'),
                'progress_state_path': str(progress_state_path),
                'temp_root': str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
