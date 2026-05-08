#!/usr/bin/env python3
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROGRESS_RUNNER = ROOT / 'scripts' / 'subagent_progress_runner.py'


def run_json(cmd, cwd=None, env=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    if proc.returncode != 0:
        raise RuntimeError(
            f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
    return json.loads(proc.stdout)


def main():
    temp_root = Path(tempfile.mkdtemp(prefix='subagent-owner-first-progress-smoke-'))
    tasks_dir = temp_root / 'tasks'
    tasks_dir.mkdir(parents=True, exist_ok=True)
    queue_path = tasks_dir / 'QUEUE.md'
    queue_path.write_text(
        '# Queue\n\n## Ready\n\n## In Progress\n\n- placeholder\n\n## Blocked\n\n## Done\n',
        encoding='utf-8',
    )

    launcher_state_path = tasks_dir / 'subagent-launcher-state-owner-first-progress-smoke.json'
    progress_state_path = tasks_dir / 'subagent-progress-state-owner-first-progress-smoke.json'
    session_state_path = temp_root / 'SESSION-STATE.md'
    owner_session_id = 'owner-parent-session-owner-first-progress-smoke'
    child_session_id = 'child-session-owner-first-progress-smoke'

    owner_session_dir = temp_root / '.openclaw' / 'agents' / 'research-agent' / 'sessions'
    owner_session_dir.mkdir(parents=True, exist_ok=True)
    owner_session_log = owner_session_dir / f'{owner_session_id}.jsonl'
    owner_session_log.write_text(
        '\n'.join(
            [
                json.dumps(
                    {
                        'type': 'message',
                        'id': 'm-external',
                        'timestamp': '2026-03-24T22:40:00.000+08:00',
                        'message': {
                            'role': 'user',
                            'content': [
                                {
                                    'type': 'text',
                                    'text': 'Feishu[bot-owner] DM from 老板 (sender_id=ou_owner_progress) [message_id=om_owner_progress]\n请继续这个长任务，给我里程碑进展。',
                                }
                            ],
                        },
                    },
                    ensure_ascii=False,
                ),
                json.dumps(
                    {
                        'type': 'message',
                        'id': 'm-internal',
                        'timestamp': '2026-03-24T22:41:00.000+08:00',
                        'message': {
                            'role': 'user',
                            'content': [
                                {
                                    'type': 'text',
                                    'text': 'System: Exec completed (internal progress bridge tick)',
                                }
                            ],
                        },
                    },
                    ensure_ascii=False,
                ),
            ]
        )
        + '\n',
        encoding='utf-8',
    )

    launcher_state_path.write_text(
        json.dumps(
            {
                'ok': True,
                'launcher_version': 'subagent-handoff-runner-v1',
                'selected_title': '@demo-agent: owner-first progress smoke',
                'queue_path': str(queue_path),
                'agent_id': 'demo-agent',
                'owner': {
                    'label': '@research-agent',
                    'agent_id': 'research-agent',
                    'session_key': 'agent:research-agent:main',
                    'session_id': owner_session_id,
                    'source': 'queue_meta',
                },
                'parent_session_key': 'agent:research-agent:main',
                'parent_session_id': owner_session_id,
                'child_session_key': 'agent:demo-agent:subagent:owner-first-progress-smoke',
                'child_session_id': child_session_id,
                'runtime': 'subagent',
                'handoff_packet': {
                    'title': '@demo-agent: owner-first progress smoke',
                    'goal': 'Verify owner-first progress narration keeps the invoking owner as the front-stage speaker.',
                    'done': 'Progress broadcast keeps explicit owner-first delivery metadata and safe fallback reply target.',
                    'reply': 'owner-first progress smoke ok',
                    'checkpoint': 'owner-first broadcast asserted',
                    'return_to_main': 'owner-first progress smoke ok',
                },
                'progress': {
                    'progress_version': 'subagent-progress-runner-v1',
                    'progress_state_path': str(progress_state_path),
                    'session_state_path': str(session_state_path),
                    'runner_command_template': 'python3 skills/orchestration-frontdoor/scripts/subagent_progress_runner.py --launcher-state <launcher-state> --milestone <milestone> --status in_progress --note <note> --write',
                },
            },
            ensure_ascii=False,
            indent=2,
        )
        + '\n',
        encoding='utf-8',
    )

    env = {
        **{k: v for k, v in os.environ.items() if k != 'HOME'},
        'HOME': str(temp_root),
    }

    result = run_json(
        [
            'python3',
            str(PROGRESS_RUNNER),
            '--launcher-state',
            str(launcher_state_path),
            '--milestone',
            'owner-first-progress-plan-landed',
            '--note',
            'owner-first progress smoke milestone',
            '--announce-mode',
            'mock',
            '--write',
        ],
        cwd=str(ROOT),
        env=env,
    )

    broadcast = result.get('broadcast') or {}
    reply_contract = broadcast.get('reply_contract') or {}
    visible_plan = reply_contract.get('visible_delivery_plan') or {}
    message = broadcast.get('message') or ''

    if '前台 Owner：@research-agent' not in message:
        raise RuntimeError(f'progress message lost explicit owner identity: {json.dumps(result, ensure_ascii=False, indent=2)}')
    if '播报策略：Owner first' not in message:
        raise RuntimeError(f'progress message missing owner-first narration hint: {json.dumps(result, ensure_ascii=False, indent=2)}')
    if visible_plan.get('strategy') != 'owner_primary_with_reply_contract_fallback':
        raise RuntimeError(f'visible delivery plan did not keep owner-first strategy: {json.dumps(result, ensure_ascii=False, indent=2)}')
    if ((visible_plan.get('owner') or {}).get('session_key')) != 'agent:research-agent:main':
        raise RuntimeError(f'visible delivery plan lost owner session key: {json.dumps(result, ensure_ascii=False, indent=2)}')
    if ((visible_plan.get('fallback_reply_target') or {}).get('kind')) != 'latest_external_event':
        raise RuntimeError(f'visible delivery plan did not preserve latest_external_event fallback: {json.dumps(result, ensure_ascii=False, indent=2)}')

    launcher_state = json.loads(launcher_state_path.read_text(encoding='utf-8'))
    persisted_plan = ((((launcher_state.get('visible_broadcast') or {}).get('progress') or {}).get('last_owner_delivery_plan')) or {})
    if persisted_plan.get('strategy') != 'owner_primary_with_reply_contract_fallback':
        raise RuntimeError(f'launcher-state did not persist owner-first delivery plan: {json.dumps(launcher_state, ensure_ascii=False, indent=2)}')

    print(
        json.dumps(
            {
                'ok': True,
                'strategy': visible_plan.get('strategy'),
                'owner_session_key': (visible_plan.get('owner') or {}).get('session_key'),
                'fallback_kind': (visible_plan.get('fallback_reply_target') or {}).get('kind'),
                'progress_state_path': str(progress_state_path),
                'launcher_state_path': str(launcher_state_path),
                'temp_root': str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == '__main__':
    main()
