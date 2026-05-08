#!/usr/bin/env python3
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

import yaml

UPSTREAM = ['npx', '-y', '@dinoxx/dinox-cli']
REMOTE_ASK_URL = 'https://aisdk.chatgo.pro/api/openapi/askai'
DINO_CONFIG = Path.home() / '.config' / 'dinox' / 'config.json'
LEGACY_SETTINGS = Path('/root/.openclaw/skills/dinoxai-notes/config/settings.json')
STOPWORDS = {
    '请', '帮我', '帮忙', '一下', '总结', '概括', '解释', '介绍', '查询', '查一下', '看看', '哪些', '什么',
    '是什么', '有哪些', '有啥', '是啥', '怎么', '如何', '是否', '一下子', '一下下', '一下吧', '吗', '呢', '呀', '啊', '吧', '的', '了', '是', '在', '和'
}


def load_token():
    import os
    for candidate in [
        os.environ.get('DINOX_AUTHORIZATION'),
        os.environ.get('DINOX_TOKEN'),
    ]:
        if candidate and candidate.strip():
            return candidate.strip()
    if DINO_CONFIG.exists():
        data = json.loads(DINO_CONFIG.read_text(encoding='utf-8'))
        candidate = (((data.get('auth') or {}).get('authorization')) or '').strip()
        if candidate:
            return candidate
    if LEGACY_SETTINGS.exists():
        data = json.loads(LEGACY_SETTINGS.read_text(encoding='utf-8'))
        candidate = (data.get('api_token') or '').strip()
        if candidate:
            return candidate
    return ''


def print_wrapper_help():
    print('Dinox unified wrapper')
    print('')
    print('Extra commands:')
    print('  dino ask [--json] [--remote-only|--local-only] [--limit N] <question>')
    print('  dino wiki ingest <url> [--type article|tweet|doc|meeting] [--dry-run]')
    print('  dino wiki query <question> [--max-results N] [--archive]')
    print('  dino wiki lint [--auto-fix] [--check-type type]')
    print('  dino wiki status')
    print('  dino wiki stats')
    print('')
    print('All other commands delegate to @dinoxx/dinox-cli')
    print('')
    print('Examples:')
    print('  dino auth status --offline')
    print('  dino note search "学习时报" --limit 5 --offline')
    print('  dino ask "我有哪些关于学习时报的笔记？"')
    print('  dino wiki ingest https://example.com/article --type article')
    print('  dino wiki query "什么是增量计算"')
    print('  dino wiki lint --auto-fix')


def normalize_delegate_args(args):
    normalized = list(args)
    if normalized[:2] == ['note', 'search'] and '--offset' not in normalized:
        normalized.extend(['--offset', '0'])
    return normalized


def delegate(args):
    result = subprocess.run(UPSTREAM + normalize_delegate_args(args))
    raise SystemExit(result.returncode)


def normalize_question(text):
    return ' '.join(text.strip().split())


def extract_keywords(question):
    text = re.sub(r'[\?？!！,，。；;：:“”"（）()【】\[\]<>《》/\\]+', ' ', question)
    chunks = [c.strip() for c in re.split(r'\s+', text) if c.strip()]
    out = []
    for chunk in chunks:
        if chunk in STOPWORDS:
            continue
        if len(chunk) <= 1:
            continue
        out.append(chunk)
    dedup = []
    for item in out:
        if item not in dedup:
            dedup.append(item)
    return dedup[:6]


def remote_ask(question, token):
    payload = json.dumps({'question': question}).encode('utf-8')
    req = urllib.request.Request(
        REMOTE_ASK_URL,
        data=payload,
        headers={'Authorization': token, 'Content-Type': 'application/json'},
        method='POST',
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read().decode('utf-8', 'replace')
            return True, json.loads(body)
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8', 'replace') if e.fp else e.reason
        return False, {'http_status': e.code, 'error': body}
    except Exception as e:
        return False, {'error': str(e)}


def run_note_search(query, limit=5):
    cmd = UPSTREAM + ['note', 'search', query, '--limit', str(limit), '--offset', '0', '--offline']
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return {'ok': False, 'error': result.stderr.strip() or result.stdout.strip()}
    try:
        data = yaml.safe_load(result.stdout) or {}
        return {'ok': True, 'data': data}
    except Exception as e:
        return {'ok': False, 'error': f'failed to parse note search output: {e}', 'raw': result.stdout}


def build_local_answer(question, limit):
    primary = run_note_search(question, limit=limit)
    keywords = extract_keywords(question)
    secondary = None
    selected = primary
    selected_query = question
    fallback_query = ' '.join(keywords).strip()
    if fallback_query and fallback_query != question:
        secondary = run_note_search(fallback_query, limit=limit)
        primary_count = ((primary.get('data') or {}).get('meta') or {}).get('total_count', 0) if primary.get('ok') else -1
        secondary_count = ((secondary.get('data') or {}).get('meta') or {}).get('total_count', 0) if secondary.get('ok') else -1
        if secondary_count > primary_count:
            selected = secondary
            selected_query = fallback_query
    if not selected.get('ok'):
        return {
            'ok': False,
            'mode': 'local-search-fallback',
            'question': question,
            'keywords': keywords,
            'error': selected.get('error') or 'local note search failed',
        }
    data = selected.get('data') or {}
    notes = data.get('notes') or []
    meta = data.get('meta') or {}
    bullets = []
    for note in notes[:limit]:
        title = note.get('title') or '(无标题)'
        summary = (note.get('summary') or '').strip().replace('\n', ' ')
        summary = re.sub(r'\s+', ' ', summary)[:220]
        bullets.append({
            'id': note.get('id'),
            'title': title,
            'summary': summary,
            'zettel_boxes': note.get('zettel_boxes') or [],
            'created_at': note.get('created_at'),
        })
    if bullets:
        first = bullets[0]
        answer = f"本地检索模式：命中 {meta.get('total_count', len(bullets))} 条，最相关的是《{first['title']}》。先看下面候选。"
    else:
        answer = '本地检索模式：未找到足够相关的笔记。建议先执行 dino sync 后再试，或换更具体的关键词。'
    return {
        'ok': True,
        'mode': 'local-search-fallback',
        'question': question,
        'search_query': selected_query,
        'keywords': keywords,
        'answer': answer,
        'meta': meta,
        'matches': bullets,
    }


def parse_ask_args(args):
    json_output = False
    remote_only = False
    local_only = False
    limit = 5
    question_parts = []
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == '--json':
            json_output = True
        elif arg == '--remote-only':
            remote_only = True
        elif arg == '--local-only':
            local_only = True
        elif arg == '--limit' and i + 1 < len(args):
            i += 1
            limit = max(1, min(20, int(args[i])))
        else:
            question_parts.append(arg)
        i += 1
    question = normalize_question(' '.join(question_parts))
    if not question:
        raise SystemExit('question is required: dino ask "你的问题"')
    return json_output, remote_only, local_only, limit, question


def print_payload(payload, as_json=False):
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(yaml.safe_dump(payload, allow_unicode=True, sort_keys=False))


def handle_ask(args):
    json_output, remote_only, local_only, limit, question = parse_ask_args(args)
    token = load_token()
    if not token:
        raise SystemExit('No Dinox auth token found. Run migrate_auth.py or configure ~/.config/dinox/config.json first.')
    if not local_only:
        ok, remote = remote_ask(question, token)
        if ok:
            payload = {
                'ok': True,
                'mode': 'remote-askai',
                'question': question,
                'response': remote,
            }
            print_payload(payload, as_json=json_output)
            return
        if remote_only:
            payload = {
                'ok': False,
                'mode': 'remote-askai',
                'question': question,
                'error': remote,
            }
            print_payload(payload, as_json=json_output)
            raise SystemExit(1)
        local_payload = build_local_answer(question, limit)
        local_payload['remote_error'] = remote
        print_payload(local_payload, as_json=json_output)
        raise SystemExit(0 if local_payload.get('ok') else 1)
    local_payload = build_local_answer(question, limit)
    print_payload(local_payload, as_json=json_output)
    raise SystemExit(0 if local_payload.get('ok') else 1)


def handle_wiki(args):
    """Handle dino wiki subcommand"""
    import subprocess
    import os
    
    WIKI_DIR = os.path.expanduser('~/.openclaw/skills/dinox-wiki-evolution')
    CLI_SCRIPT = os.path.join(WIKI_DIR, 'cli.py')
    
    if not os.path.exists(CLI_SCRIPT):
        raise SystemExit(f'Dinox Wiki not found at {CLI_SCRIPT}. Please install dinox-wiki-evolution skill.')
    
    # 调用 cli.py
    cmd = ['python3', CLI_SCRIPT] + args
    result = subprocess.run(cmd)
    raise SystemExit(result.returncode)


def main():
    args = sys.argv[1:]
    if not args:
        print_wrapper_help()
        raise SystemExit(0)
    if args[0] in ('-h', '--help', 'help'):
        print_wrapper_help()
        raise SystemExit(0)
    if args[0] == 'ask':
        handle_ask(args[1:])
    if args[0] == 'wiki':
        handle_wiki(args[1:])
    delegate(args)


if __name__ == '__main__':
    main()
