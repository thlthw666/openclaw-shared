#!/usr/bin/env python3
import argparse
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES_PATH = ROOT / 'data' / 'rtk_rules.json'


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    return max(1, int(len(text) / 4))


def load_rules():
    if not RULES_PATH.exists():
        return []
    return json.loads(RULES_PATH.read_text(encoding='utf-8'))


def dedupe_lines(lines):
    seen = set()
    out = []
    for line in lines:
        key = line.strip()
        if key in seen:
            continue
        seen.add(key)
        out.append(line)
    return out


def compress_generic(text: str, max_lines: int = 80) -> dict:
    lines = text.splitlines()
    non_empty = [l for l in lines if l.strip()]
    deduped = dedupe_lines(non_empty)
    kept = deduped[:max_lines]
    return {'mode': 'generic', 'original_lines': len(lines), 'deduped_lines': len(deduped), 'kept_lines': len(kept), 'text': '\n'.join(kept)}


def compress_git_status(text: str) -> dict:
    lines = [l for l in text.splitlines() if l.strip()]
    kept = [l for l in lines if l[:2].strip() or 'nothing to commit' in l.lower()]
    return {'mode': 'git_status', 'original_lines': len(lines), 'kept_lines': len(kept), 'text': '\n'.join(kept[:40])}


def compress_git_diff(text: str) -> dict:
    lines = text.splitlines()
    kept = [line for line in lines if line.startswith('diff --git') or line.startswith('index ') or line.startswith('@@') or line.startswith('+') or line.startswith('-')]
    return {'mode': 'git_diff', 'original_lines': len(lines), 'kept_lines': len(kept), 'text': '\n'.join(kept[:120])}


def compress_find(text: str) -> dict:
    lines = [l for l in text.splitlines() if l.strip()]
    grouped = Counter()
    for line in lines:
        parts = Path(line).parts
        key = parts[0] if parts else '.'
        grouped[key] += 1
    summary = [f'{k}: {v}' for k, v in grouped.items()]
    preview = lines[:40]
    return {'mode': 'find', 'original_lines': len(lines), 'kept_lines': len(summary) + len(preview), 'text': 'Summary:\n' + '\n'.join(summary) + '\n\nPreview:\n' + '\n'.join(preview)}


def compress_test_output(text: str) -> dict:
    lines = text.splitlines()
    kept = []
    for line in lines:
        low = line.lower()
        if any(token in low for token in ['failed', 'error', 'traceback', 'assert', 'passed', 'collected', 'warning']):
            kept.append(line)
    return {'mode': 'test_output', 'original_lines': len(lines), 'kept_lines': len(kept), 'text': '\n'.join(kept[:120])}


def compress_read(text: str) -> dict:
    """read/cat/head/tail: if >80 lines, keep summary + first 5 + last 5."""
    lines = text.splitlines()
    if len(lines) <= 80:
        return {'mode': 'read', 'original_lines': len(lines), 'kept_lines': len(lines), 'text': text, 'strategy': 'full'}
    first5 = lines[:5]
    last5 = lines[-5:]
    omitted = len(lines) - 10
    text_out = '\n'.join(first5) + f'\n\n... [{omitted} lines omitted] ...\n\n' + '\n'.join(last5)
    return {'mode': 'read', 'original_lines': len(lines), 'kept_lines': 12, 'text': text_out, 'strategy': 'head_tail', 'total_lines': len(lines), 'omitted': omitted}


def compress_web_fetch(text: str) -> dict:
    """web_fetch/curl/wget: strip HTML tags, JS, CSS; keep text body."""
    # Remove script/style blocks first (before tag stripping to avoid leaving content behind)
    t = re.sub(r'(?is)<script[^>]*>.*?</script>', '', text)
    t = re.sub(r'(?is)<style[^>]*>.*?</style>', '', t)
    t = re.sub(r'<[^>]+>', ' ', t)
    cleaned = re.sub(r'\s+', ' ', t).strip()
    return {'mode': 'web_fetch', 'original_lines': cleaned.count('\n') + 1, 'kept_lines': cleaned.count('\n') + 1, 'text': cleaned, 'strategy': 'strip_html'}


def compress_sessions_history(text: str) -> dict:
    """sessions_history: group by role + normalized pattern, preserve only compact summaries."""
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        return {'mode': 'sessions_history', 'original_lines': 0, 'kept_lines': 0, 'text': '', 'strategy': 'role_pattern_grouped'}

    role_totals = Counter()
    pattern_totals = Counter()
    pattern_examples = {}
    pattern_order = []

    def normalize_excerpt(value: str) -> str:
        normalized = re.sub(r'\b\d+\b', '#', value)
        normalized = re.sub(r'\b[0-9a-f]{8,}\b', '<id>', normalized, flags=re.IGNORECASE)
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        return normalized

    for line in lines:
        role_match = re.match(r'^(user|assistant|system|tool)[:\s]', line, re.IGNORECASE)
        if role_match:
            role = role_match.group(1).lower()
            content = line[role_match.end():].strip()
            tool_match = re.search(r'tool_call[s]?[:\s]+(\w+)', line, re.IGNORECASE)
            base_excerpt = f'tool_call {tool_match.group(1)}' if tool_match else content[:80]
        else:
            role = 'unknown'
            base_excerpt = line.strip()[:80]

        role_totals[role] += 1
        normalized = normalize_excerpt(base_excerpt)
        key = f'{role}:{normalized}'
        pattern_totals[key] += 1
        if key not in pattern_examples:
            pattern_examples[key] = base_excerpt
            pattern_order.append(key)

    kept = []
    role_summary = ', '.join(f'{role} x{count}' for role, count in role_totals.items())
    kept.append(f'Role summary: {role_summary}')
    for key in pattern_order[:12]:
        role, _ = key.split(':', 1)
        count = pattern_totals[key]
        example = pattern_examples[key]
        prefix = f'{role} x{count}:' if count > 1 else f'{role}:'
        kept.append(f'{prefix} {example}'[:140])
    if len(pattern_order) > 12:
        kept.append(f'... {len(pattern_order) - 12} more grouped patterns omitted ...')

    return {
        'mode': 'sessions_history',
        'original_lines': len(lines),
        'kept_lines': len(kept),
        'text': '\n'.join(kept),
        'strategy': 'role_pattern_grouped',
        'unique_patterns': len(pattern_order),
    }



def compress_memory_get(text: str) -> dict:
    """memory_get/memory_search: keep key hit segments, max 3 per file."""
    lines = text.splitlines()
    segments = []
    current_file = None
    file_counts = {}
    for line in lines:
        file_match = re.match(r'^([/~.\w/-]+\.\w+[:\d]*):', line)
        if file_match:
            current_file = file_match.group(1)
            if current_file not in file_counts:
                file_counts[current_file] = 0
        if current_file and file_counts.get(current_file, 0) < 3:
            if line.strip():
                segments.append(line.strip()[:200])
                file_counts[current_file] = file_counts.get(current_file, 0) + 1
        elif not current_file and line.strip():
            segments.append(line.strip()[:200])
    return {'mode': 'memory_get', 'original_lines': len(lines), 'kept_lines': len(segments), 'text': '\n'.join(segments[:60]), 'strategy': 'key_segments_max3'}


def compress_feishu_fetch_doc(text: str) -> dict:
    """feishu_fetch_doc: keep h1/h2/h3 headings + first 100 chars of body under each."""
    lines = text.splitlines()
    headings = []
    current_heading = None
    current_body = []
    for line in lines:
        m = re.match(r'^(#{1,3})\s+(.+)', line)
        if m:
            if current_heading:
                body_excerpt = ' '.join(current_body)[:100]
                headings.append(f'{current_heading}\n{body_excerpt}')
            current_heading = line
            current_body = []
        elif current_heading:
            current_body.append(line.strip())
    if current_heading:
        body_excerpt = ' '.join(current_body)[:100]
        headings.append(f'{current_heading}\n{body_excerpt}')
    return {'mode': 'feishu_fetch_doc', 'original_lines': len(lines), 'kept_lines': len(headings), 'text': '\n'.join(headings), 'strategy': 'headings_only'}


def infer_mode(command: str) -> tuple[str, dict | None]:
    cmd = command.strip()
    for rule in load_rules():
        for prefix in rule.get('match_prefixes', []):
            clean_prefix = prefix.lstrip('^')
            if cmd.startswith(clean_prefix):
                return rule['mode'], rule
    return 'generic', None


def compress_by_mode(text: str, mode: str) -> dict:
    if mode == 'git_status':
        return compress_git_status(text)
    if mode == 'git_diff':
        return compress_git_diff(text)
    if mode == 'find':
        return compress_find(text)
    if mode == 'test_output':
        return compress_test_output(text)
    if mode == 'read':
        return compress_read(text)
    if mode == 'web_fetch':
        return compress_web_fetch(text)
    if mode == 'sessions_history':
        return compress_sessions_history(text)
    if mode == 'memory_get':
        return compress_memory_get(text)
    if mode == 'feishu_fetch_doc':
        return compress_feishu_fetch_doc(text)
    return compress_generic(text)


def run_and_compress(command: str, cwd: str | None):
    raw = subprocess.check_output(command, shell=True, cwd=cwd, text=True, stderr=subprocess.STDOUT)
    mode, rule = infer_mode(command)
    compressed = compress_by_mode(raw, mode)
    raw_tokens = estimate_tokens(raw)
    compressed_tokens = estimate_tokens(compressed['text'])
    savings = 0 if raw_tokens == 0 else round((raw_tokens - compressed_tokens) / raw_tokens, 4)
    return {
        'command': command,
        'mode': mode,
        'rule': rule,
        'raw_text': raw,
        'raw_chars': len(raw),
        'compressed_chars': len(compressed['text']),
        'raw_tokens_est': raw_tokens,
        'compressed_tokens_est': compressed_tokens,
        'savings_rate_est': savings,
        'compression_meta': compressed,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--command', required=True)
    parser.add_argument('--cwd', default=None)
    parser.add_argument('--write-out', default=None)
    args = parser.parse_args()
    result = run_and_compress(args.command, args.cwd)
    if args.write_out:
        Path(args.write_out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
