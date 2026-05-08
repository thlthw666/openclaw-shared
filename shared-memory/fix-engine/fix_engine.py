#!/usr/bin/env python3
"""
FIX Engine - 6代理共同进化核心引擎
用法:
  python3 fix_engine.py report <agent> <error_type> <description>
  python3 fix_engine.py analyze
  python3 fix_engine.py sync
  python3 fix_engine.py status
  python3 fix_engine.py scan
"""

import json, os, sys, hashlib, re
from datetime import datetime, timezone
from pathlib import Path
from collections import defaultdict

BASE = Path('/root/.openclaw')
FIX_DIR = BASE / 'shared-memory' / 'fix-engine'
ERRORS_FILE = FIX_DIR / 'shared-errors.jsonl'
CANDIDATES_FILE = FIX_DIR / 'fix-candidates.json'
HISTORY_FILE = FIX_DIR / 'fix-history.jsonl'
SHARED_RULES = BASE / 'shared-memory' / 'agent-runtime-rules-v2.md'

AGENTS = ['general-agent','cognitive-agent','stock-analyst-agent','tech-explorer-agent','trend-agent','writer-agent']
AGENT_WORKSPACE = {a: BASE / f'workspace-{a}' for a in AGENTS}

def now_iso():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

def short_id(text):
    return hashlib.md5(text.encode()).hexdigest()[:8]

def load_errors():
    errors = []
    if ERRORS_FILE.exists():
        for line in ERRORS_FILE.read_text(errors='replace').splitlines():
            line = line.strip()
            if line:
                try: errors.append(json.loads(line))
                except: pass
    return errors

def append_jsonl(path, record):
    with open(path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(record, ensure_ascii=False) + '\n')

PATTERN_RULES = {
    'tool_failure':      '工具调用失败时，先检查参数格式，再考虑降级方案；连续失败2次则切换备用工具',
    'auth_error':        '鉴权失败时，先调用 feishu_oauth revoke 重置授权，再重试；不要在过期 token 上反复重试',
    'timeout':           '超时操作使用 yieldMs 延长等待，或拆分为更小任务；单任务超时上限60s',
    'feishu_api':        'Feishu API 失败时，检查 OAuth 授权状态；遇到 awaiting_authorization 先等授权再操作',
    'model_error':       '模型调用失败时，按 fallback 链切换：primary -> zhongzhuan:once -> sub2api/gpt-5.4',
    'session_corrupt':   '会话出现400/transcript污染时，立即 reset 新 session，不在原 session 续写',
    'file_not_found':    '文件路径错误时，先用 find 确认实际路径，再调用工具；不要猜路径',
    'permission_denied': '权限不足时，检查文件所有者和权限位，必要时用 elevated 模式',
    'context_overflow':  '上下文超70%时立即 flush 到 daily notes，超85%停止新任务先 flush',
    'routing_error':     'Feishu routing 匹配失败时，检查根级 bindings[]，不依赖默认 agent 兜底',
    'cron_error':        'Cron 任务 error 时，先手动 run 验证逻辑，再判断是配置还是运行时异常',
    'delivery_failed':   '飞书消息投递失败时，省略显式 target 参数，让系统自动路由到当前会话',
}

ERROR_SCAN_PATTERNS = [
    (r'400 Improperly formed request', 'session_corrupt'),
    (r'token.?expired|awaiting_authorization', 'auth_error'),
    (r'Cannot find module|MODULE_NOT_FOUND', 'file_not_found'),
    (r'EACCES|permission denied', 'permission_denied'),
    (r'timeout|ETIMEDOUT|504', 'timeout'),
    (r'All models failed|model.*error', 'model_error'),
    (r'No route binding matched', 'routing_error'),
    (r'delivery failed|message.*fail', 'delivery_failed'),
]

def suggest_rule(error_type, description):
    for pattern, rule in PATTERN_RULES.items():
        if pattern in error_type.lower() or pattern in description.lower():
            return rule
    return f'遇到 {error_type} 时，先记录根因，分析是否跨代理可复用，再写入修复规则'

def cmd_report(args):
    if len(args) < 3:
        print('用法: report <agent> <error_type> <description>')
        sys.exit(1)
    agent, error_type = args[0], args[1]
    description = ' '.join(a for a in args[2:] if not a.startswith('--'))
    skill = args[args.index('--skill')+1] if '--skill' in args else None
    error_id = short_id(f'{agent}{error_type}{description[:60]}')
    existing = load_errors()
    same_type = [e for e in existing if e.get('error_type') == error_type]
    occurrence = len(same_type) + 1
    priority = 'P0' if occurrence >= 3 else ('P1' if occurrence >= 2 else 'P2')
    agents_affected = list(set([e['agent'] for e in same_type] + [agent]))
    cross_agent = len(agents_affected) > 1
    record = {'id': error_id, 'ts': now_iso(), 'agent': agent, 'error_type': error_type,
              'description': description, 'skill': skill, 'occurrence': occurrence,
              'priority': priority, 'cross_agent': cross_agent, 'agents_affected': agents_affected, 'status': 'open'}
    FIX_DIR.mkdir(parents=True, exist_ok=True)
    append_jsonl(ERRORS_FILE, record)
    print(f'[FIX] 已记录 {error_id} | {priority} | 第{occurrence}次 | 跨代理:{cross_agent}')
    if priority in ('P0','P1'):
        print(f'  ⚠️  建议运行: fix_engine.py analyze && fix_engine.py sync')
    return record

def cmd_analyze():
    errors = load_errors()
    open_errors = [e for e in errors if e.get('status') == 'open']
    if not open_errors:
        print('[FIX] 无待处理错误')
        return []
    by_type = defaultdict(list)
    for e in open_errors:
        by_type[e['error_type']].append(e)
    priority_order = {'P0':0,'P1':1,'P2':2}
    candidates = []
    for error_type, errs in by_type.items():
        max_occ = max(e.get('occurrence',1) for e in errs)
        top_p = min([e.get('priority','P2') for e in errs], key=lambda p: priority_order.get(p,3))
        all_agents = list(set(e['agent'] for e in errs))
        cross = len(all_agents) > 1
        latest = sorted(errs, key=lambda x: x['ts'], reverse=True)[0]
        candidates.append({'id': short_id(error_type), 'error_type': error_type, 'priority': top_p,
            'occurrence': max_occ, 'cross_agent': cross, 'agents_affected': all_agents,
            'fix_target': 'shared-rules' if cross else f'agent:{all_agents[0]}',
            'latest_description': latest['description'],
            'suggested_rule': suggest_rule(error_type, latest['description']),
            'status': 'pending', 'created_at': now_iso(),
            'source_errors': [e['id'] for e in errs]})
    candidates.sort(key=lambda x: priority_order.get(x['priority'],3))
    FIX_DIR.mkdir(parents=True, exist_ok=True)
    CANDIDATES_FILE.write_text(json.dumps(candidates, ensure_ascii=False, indent=2))
    print(f'[FIX] 分析完成，{len(candidates)} 个修复候选:')
    for c in candidates:
        tag = '🌐跨代理' if c['cross_agent'] else f'🤖{c["agents_affected"][0]}'
        print(f'  [{c["priority"]}] {c["error_type"]} x{c["occurrence"]} -> {tag}')
        print(f'       {c["suggested_rule"][:90]}')
    print('\n运行 fix_engine.py sync 写入各代理规则文件')
    return candidates

def cmd_sync():
    if not CANDIDATES_FILE.exists():
        print('[FIX] 无候选，请先 analyze')
        return
    candidates = json.loads(CANDIDATES_FILE.read_text())
    pending = [c for c in candidates if c['status'] == 'pending']
    if not pending:
        print('[FIX] 无待同步修复')
        return
    today = datetime.now().strftime('%Y-%m-%d')
    synced = 0
    for c in pending:
        if c['priority'] == 'P2' and c['occurrence'] < 2:
            print(f'  ⏭  跳过P2单次: {c["error_type"]}')
            continue
        rule_block = (f'\n## R-FIX-{today}-{c["id"]} {c["error_type"]}\n'
            f'- **优先级**: {c["priority"]} | **出现**: {c["occurrence"]}次 | **跨代理**: {"是" if c["cross_agent"] else "否"}\n'
            f'- **规则**: {c["suggested_rule"]}\n'
            f'- **影响**: {", ".join(c["agents_affected"])}\n'
            f'- **来源**: FIX Engine 自动生成 {c["created_at"]}\n')
        written = False
        if c['cross_agent']:
            with open(SHARED_RULES, 'a', encoding='utf-8') as f:
                f.write(rule_block)
            print(f'  ✅ [共享规则] {c["error_type"]}')
            written = True
        else:
            agent = c['agents_affected'][0]
            ws = AGENT_WORKSPACE.get(agent)
            if ws:
                rules_file = ws / 'memory-system' / 'Evolution-Rules.md'
                target_file = rules_file if rules_file.exists() else ws / '.learnings' / 'LEARNINGS.md'
                target_file.parent.mkdir(parents=True, exist_ok=True)
                with open(target_file, 'a', encoding='utf-8') as f:
                    f.write(rule_block)
                print(f'  ✅ [{agent}] {target_file.name}')
                written = True
        if written:
            c['status'] = 'synced'
            c['synced_at'] = now_iso()
            append_jsonl(HISTORY_FILE, c)
            synced += 1
    CANDIDATES_FILE.write_text(json.dumps(candidates, ensure_ascii=False, indent=2))
    # 标记原始错误为 fixed
    synced_ids = set()
    for c in candidates:
        if c['status'] == 'synced':
            synced_ids.update(c.get('source_errors', []))
    if synced_ids and ERRORS_FILE.exists():
        lines = []
        for line in ERRORS_FILE.read_text(errors='replace').splitlines():
            if line.strip():
                try:
                    obj = json.loads(line)
                    if obj.get('id') in synced_ids:
                        obj['status'] = 'fixed'
                    lines.append(json.dumps(obj, ensure_ascii=False))
                except: lines.append(line)
        ERRORS_FILE.write_text('\n'.join(lines) + '\n')
    print(f'\n[FIX] 同步完成，{synced} 条规则已写入各代理')

def cmd_status():
    errors = load_errors()
    open_e = [e for e in errors if e.get('status') == 'open']
    fixed_e = [e for e in errors if e.get('status') == 'fixed']
    print('=' * 50)
    print('FIX Engine 状态')
    print('=' * 50)
    print(f'总错误: {len(errors)} | 待处理: {len(open_e)} | 已修复: {len(fixed_e)}')
    if open_e:
        print('\n待处理错误:')
        by_p = defaultdict(list)
        for e in open_e: by_p[e.get('priority','P2')].append(e)
        for p in ['P0','P1','P2']:
            for e in by_p[p]:
                cross = '🌐' if e.get('cross_agent') else '  '
                print(f'  [{p}]{cross} {e["error_type"]} | {e["agent"]} | {e["ts"][:10]}')
                print(f'       {e["description"][:80]}')
    if CANDIDATES_FILE.exists():
        cands = json.loads(CANDIDATES_FILE.read_text())
        pending = [c for c in cands if c['status'] == 'pending']
        if pending:
            print(f'\n待同步候选: {len(pending)} 个，运行 sync 执行')

def cmd_scan():
    """扫描近期 session 日志，自动识别并上报错误"""
    found = 0
    for agent in AGENTS:
        session_dir = BASE / 'agents' / agent / 'sessions'
        if not session_dir.exists(): continue
        files = sorted(session_dir.glob('*.jsonl'), key=lambda x: x.stat().st_mtime, reverse=True)[:5]
        for fpath in files:
            if any(x in fpath.name for x in ['.reset.', '.deleted.', '.stuck.']): continue
            try:
                text = fpath.read_text(errors='replace')
                # 只看最近的内容（尾部10KB）
                if len(text) > 10240: text = text[-10240:]
                for pattern, error_type in ERROR_SCAN_PATTERNS:
                    matches = re.findall(pattern, text, re.IGNORECASE)
                    if matches:
                        desc = f'自动扫描发现: {matches[0]} in {fpath.name}'
                        cmd_report([agent, error_type, desc])
                        found += 1
            except: pass
    print(f'\n[FIX] 扫描完成，发现 {found} 个潜在问题')
    if found > 0:
        print('运行 analyze && sync 生成并应用修复')

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)
    cmd = sys.argv[1]
    args = sys.argv[2:]
    if cmd == 'report': cmd_report(args)
    elif cmd == 'analyze': cmd_analyze()
    elif cmd == 'sync': cmd_sync()
    elif cmd == 'status': cmd_status()
    elif cmd == 'scan': cmd_scan()
    else:
        print(f'未知命令: {cmd}')
        sys.exit(1)

if __name__ == '__main__':
    main()
