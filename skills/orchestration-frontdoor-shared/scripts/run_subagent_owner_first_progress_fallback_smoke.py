#!/usr/bin/env python3
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL_SCRIPTS = ROOT / 'scripts'


def load_module(module_name: str, path: Path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def run_case(label: str, scripts_dir: Path):
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    visible_bridge = load_module(f'{label}_subagent_visible_bridge', scripts_dir / 'subagent_visible_bridge.py')
    last_mile = load_module(f'{label}_subagent_last_mile_delivery', scripts_dir / 'subagent_last_mile_delivery.py')

    launcher_state = {
        'ok': True,
        'launcher_version': 'subagent-handoff-runner-v1',
        'selected_title': '@demo-agent: owner-first fallback smoke',
        'agent_id': 'demo-agent',
        'owner': {
            'label': '@research-agent',
            'agent_id': 'research-agent',
            'session_key': 'agent:research-agent:main',
            'session_id': 'missing-owner-session-for-fallback-smoke',
            'source': 'queue_meta',
        },
        'parent_session_key': 'agent:research-agent:main',
        'parent_session_id': 'missing-owner-session-for-fallback-smoke',
        'handoff_packet': {
            'title': '@demo-agent: owner-first fallback smoke',
            'agent_id': 'demo-agent',
        },
    }
    target = {
        'key': 'agent:research-agent:main',
        'sessionId': 'missing-owner-session-for-fallback-smoke',
        'source': 'launcher-state',
    }

    contract = visible_bridge.resolve_reply_contract(target, launcher_state)
    visible_plan = contract.get('visible_delivery_plan') or {}
    if contract.get('status') != 'error':
        raise RuntimeError(f'[{label}] expected error fallback contract, got: {json.dumps(contract, ensure_ascii=False, indent=2)}')
    if visible_plan.get('strategy') != 'owner_primary_with_reply_contract_fallback':
        raise RuntimeError(f'[{label}] fallback contract lost owner-first strategy: {json.dumps(contract, ensure_ascii=False, indent=2)}')
    if not visible_plan.get('owner_primary'):
        raise RuntimeError(f'[{label}] fallback contract should keep owner_primary=true: {json.dumps(contract, ensure_ascii=False, indent=2)}')
    if ((visible_plan.get('owner') or {}).get('session_key')) != 'agent:research-agent:main':
        raise RuntimeError(f'[{label}] fallback contract lost owner session key: {json.dumps(contract, ensure_ascii=False, indent=2)}')
    if ((visible_plan.get('session_note_target') or {}).get('session_key')) != 'agent:research-agent:main':
        raise RuntimeError(f'[{label}] fallback contract lost session note target: {json.dumps(contract, ensure_ascii=False, indent=2)}')

    delivery = last_mile.deliver_last_mile_message('owner-first fallback smoke', reply_contract=contract)
    if delivery.get('sent'):
        raise RuntimeError(f'[{label}] fallback smoke should not send external last-mile without a resolved target: {json.dumps(delivery, ensure_ascii=False, indent=2)}')
    if delivery.get('delivery_plan_strategy') != 'owner_primary_with_reply_contract_fallback':
        raise RuntimeError(f'[{label}] last-mile fallback lost owner-first delivery strategy: {json.dumps(delivery, ensure_ascii=False, indent=2)}')
    if not delivery.get('owner_primary'):
        raise RuntimeError(f'[{label}] last-mile fallback should still expose owner_primary=true: {json.dumps(delivery, ensure_ascii=False, indent=2)}')

    return {
        'reply_contract_status': contract.get('status'),
        'delivery_plan_strategy': delivery.get('delivery_plan_strategy'),
        'owner_primary': delivery.get('owner_primary'),
        'owner_session_key': (visible_plan.get('owner') or {}).get('session_key'),
        'session_note_target': (visible_plan.get('session_note_target') or {}).get('session_key'),
    }


def main():
    results = {
        'shared_core': run_case('shared_core', LOCAL_SCRIPTS),
    }
    print(json.dumps({'ok': True, 'results': results}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
