#!/usr/bin/env python3
"""
SimplerMem自动化触发器
每天自动运行记忆优化，无需手动干预

Usage: 由HEARTBEAT.md自动调用
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime, timedelta


DEFAULT_WORKSPACE = Path.home() / '.openclaw' / 'workspace'
AUTO_APPLY_THRESHOLD = 0.70  # 密度>0.7自动应用（预留）
CHECK_INTERVAL_HOURS = 20    # 20小时检查一次


def _is_workspace(path: Path) -> bool:
    return path.exists() and (path / 'memory').exists()


def _unique_paths(paths):
    seen = set()
    for p in paths:
        if not p:
            continue
        rp = str(Path(p).expanduser().resolve())
        if rp in seen:
            continue
        seen.add(rp)
        yield Path(rp)


def _discover_workspaces():
    base = Path.home() / '.openclaw'
    if not base.exists():
        return []
    return sorted([p for p in base.glob('workspace*') if p.is_dir()])


def resolve_workspace() -> Path:
    env_workspace = os.environ.get('OPENCLAW_WORKSPACE')
    script_workspace = Path(__file__).resolve().parents[2]
    cwd = Path.cwd()

    candidates = list(_unique_paths([
        env_workspace,
        script_workspace,
        cwd,
        cwd.parent,
        *_discover_workspaces(),
        DEFAULT_WORKSPACE,
    ]))

    valid = [candidate for candidate in candidates if _is_workspace(candidate)]
    if valid:
        def _rank(path: Path):
            memory_dir = path / 'memory'
            today_file = memory_dir / f"{datetime.now().strftime('%Y-%m-%d')}.md"
            try:
                latest_mtime = max((f.stat().st_mtime for f in memory_dir.glob('20*.md')), default=0)
            except Exception:
                latest_mtime = 0
            return (
                1 if today_file.exists() else 0,
                1 if (path / 'AGENTS.md').exists() else 0,
                int(latest_mtime),
                1 if path != DEFAULT_WORKSPACE else 0,
            )

        return max(valid, key=_rank)

    return Path(env_workspace).expanduser().resolve() if env_workspace else DEFAULT_WORKSPACE


WORKSPACE = resolve_workspace()
STATE_FILE = WORKSPACE / 'memory' / 'optimization_state.json'
OPTIMIZER_SCRIPT = WORKSPACE / 'skills' / 'memory-optimizer' / 'optimize.py'


def load_state():
    """加载上次运行状态"""
    if STATE_FILE.exists():
        with open(STATE_FILE, encoding='utf-8') as f:
            return json.load(f)
    return {'last_run': '2000-01-01T00:00:00', 'total_runs': 0}


def save_state(state):
    """保存运行状态"""
    STATE_FILE.parent.mkdir(exist_ok=True)
    with open(STATE_FILE, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def should_run():
    """检查是否需要运行优化"""
    state = load_state()
    last_run = datetime.fromisoformat(state['last_run'])
    elapsed = datetime.now() - last_run

    return elapsed > timedelta(hours=CHECK_INTERVAL_HOURS)


def run_optimization():
    """运行SimplerMem优化"""
    if not OPTIMIZER_SCRIPT.exists():
        return {
            'success': False,
            'message': f'⚠️ optimize.py 不存在: {OPTIMIZER_SCRIPT}'
        }

    try:
        env = os.environ.copy()
        env['OPENCLAW_WORKSPACE'] = str(WORKSPACE)

        # 运行优化脚本
        result = subprocess.run(
            ['python3', str(OPTIMIZER_SCRIPT), '--quiet'],
            capture_output=True,
            text=True,
            timeout=360,
            env=env,
            cwd=str(WORKSPACE),
        )

        if result.returncode == 0:
            # 检查是否有优化结果
            today = datetime.now().strftime('%Y-%m-%d')
            optimized_file = WORKSPACE / 'memory' / f'{today}.optimized.md'

            if optimized_file.exists():
                # TODO: 解析密度分数，自动应用高质量优化
                # 当前版本：总是生成.optimized.md供手动审核
                return {
                    'success': True,
                    'message': f'✅ 记忆已优化，请审核: memory/{today}.optimized.md',
                    'file': str(optimized_file)
                }

            return {
                'success': True,
                'message': '✅ 记忆优化完成（无需处理）'
            }

        stderr = (result.stderr or '').strip()
        stdout = (result.stdout or '').strip()
        detail = stderr or stdout or f'return code {result.returncode}'
        return {
            'success': False,
            'message': f'⚠️ 优化失败: {detail}'
        }

    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'message': '⚠️ 优化超时（>360秒）'
        }
    except Exception as e:
        return {
            'success': False,
            'message': f'⚠️ 优化异常: {e}'
        }


def main():
    """主入口"""
    # 检查是否需要运行
    if not should_run():
        # 静默退出（不输出HEARTBEAT_OK，避免干扰）
        return 0

    # 运行优化
    result = run_optimization()

    # 更新状态
    state = load_state()
    state['last_run'] = datetime.now().isoformat()
    state['total_runs'] += 1
    state['last_result'] = result
    state['workspace'] = str(WORKSPACE)
    save_state(state)

    # 输出结果（仅在有内容时）
    if result['success'] and 'optimized.md' in result['message']:
        print(result['message'])

    return 0 if result['success'] else 1


if __name__ == '__main__':
    sys.exit(main())
