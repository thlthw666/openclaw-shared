#!/usr/bin/env python3
"""
rtk_router_hook.py

RTK compression hook for Governor routing layer.
Receives raw command + raw output, checks rtk_rules.json for a matching rule,
and returns compressed context if estimated savings >= 0.15.

Designed to be called from Governor after it decides "this task needs exec"
and before the compressed context is passed to the model.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES_PATH = ROOT / 'data' / 'rtk_rules.json'

# Import the compress functions from rtk_exec_proxy
# We inline them here to keep this hook self-contained and avoid circular imports
import re


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    return max(1, int(len(text) / 4))


def load_rules():
    if not RULES_PATH.exists():
        return []
    return json.loads(RULES_PATH.read_text(encoding='utf-8'))


def infer_mode(command: str, rules=None) -> tuple[str, dict | None]:
    if rules is None:
        rules = load_rules()
    cmd = command.strip()
    for rule in rules:
        for prefix in rule.get('match_prefixes', []):
            # Strip leading ^ anchor for prefix matching
            clean_prefix = prefix.lstrip('^')
            if cmd.startswith(clean_prefix):
                return rule['mode'], rule
    return 'generic', None


# ─── compress functions ────────────────────────────────────────────────────────

def compress_git_status(text: str) -> dict:
    lines = [l for l in text.splitlines() if l.strip()]
    kept = [l for l in lines if l[:2].strip() or 'nothing to commit' in l.lower()]
    return {'mode': 'git_status', 'kept_lines': len(kept[:40]), 'text': '\n'.join(kept[:40])}


def compress_git_diff(text: str) -> dict:
    lines = text.splitlines()
    kept = [line for line in lines
            if line.startswith(('diff --git', 'index ', '@@', '+', '-'))]
    return {'mode': 'git_diff', 'kept_lines': len(kept[:120]), 'text': '\n'.join(kept[:120])}


def compress_find(text: str) -> dict:
    from collections import Counter
    lines = [l for l in text.splitlines() if l.strip()]
    grouped = Counter()
    for line in lines:
        parts = Path(line).parts
        key = parts[0] if parts else '.'
        grouped[key] += 1
    summary = [f'{k}: {v}' for k, v in grouped.items()]
    preview = lines[:40]
    text_out = 'Summary:\n' + '\n'.join(summary) + '\n\nPreview:\n' + '\n'.join(preview)
    return {'mode': 'find', 'kept_lines': len(summary) + len(preview), 'text': text_out}


def compress_test_output(text: str) -> dict:
    lines = text.splitlines()
    kept = [line for line in lines
            if any(tok in line.lower() for tok in ['failed', 'error', 'traceback', 'assert', 'passed', 'collected', 'warning'])]
    return {'mode': 'test_output', 'kept_lines': len(kept[:120]), 'text': '\n'.join(kept[:120])}


def compress_read(text: str) -> dict:
    """
    read / cat / head / tail: if > 80 lines, keep summary + first 5 + last 5.
    Detects head/tail intent from command context if provided via meta.
    """
    lines = text.splitlines()
    if len(lines) <= 80:
        return {'mode': 'read', 'kept_lines': len(lines), 'text': text, 'strategy': 'full'}
    # Keep first 5 + last 5 + a "... [N lines omitted] ..." marker
    first5 = lines[:5]
    last5 = lines[-5:]
    omitted = len(lines) - 10
    summary = f'--- {len(lines)} total lines: first 5 + last 5 shown ---'
    text_out = '\n'.join(first5) + f'\n\n... [{omitted} lines omitted] ...\n\n' + '\n'.join(last5)
    return {'mode': 'read', 'kept_lines': 12, 'text': text_out, 'strategy': 'head_tail', 'total_lines': len(lines), 'omitted': omitted}


def compress_web_fetch(text: str) -> dict:
    """
    web_fetch / curl / wget: strip HTML tags, JS, CSS noise; keep text body.
    Remove script/style blocks FIRST (before tag stripping) so their content
    is not left behind as orphaned text after tags are replaced with spaces.
    """
    # Remove script/style blocks first
    t = re.sub(r'(?is)<script[^>]*>.*?</script>', '', text)
    t = re.sub(r'(?is)<style[^>]*>.*?</style>', '', t)
    # Then strip remaining tags
    t = re.sub(r'<[^>]+>', ' ', t)
    # Collapse whitespace
    cleaned = re.sub(r'\s+', ' ', t).strip()
    return {'mode': 'web_fetch', 'kept_lines': cleaned.count('\n') + 1, 'text': cleaned, 'strategy': 'strip_html'}


def compress_sessions_history(text: str) -> dict:
    """
    sessions_history: summarize by role and normalized message pattern instead of line-by-line replay.
    This avoids negative savings on repetitive short messages.
    """
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        return {'mode': 'sessions_history', 'kept_lines': 0, 'text': '', 'strategy': 'role_pattern_grouped'}

    from collections import Counter
    role_totals = Counter()
    pattern_totals = Counter()
    pattern_examples = {}
    ordered_keys = []

    def normalize_excerpt(value: str) -> str:
        value = re.sub(r'\b\d+\b', '#', value)
        value = re.sub(r'\b[0-9a-f]{8,}\b', '<id>', value, flags=re.IGNORECASE)
        value = re.sub(r'\s+', ' ', value).strip()
        return value

    for line in lines:
        role_match = re.match(r'^(user|assistant|system|tool)[:\s]', line, re.IGNORECASE)
        if role_match:
            role = role_match.group(1).lower()
            content = line[role_match.end():].strip()
            tool_match = re.search(r'tool_call[s]?[:\s]+(\w+)', line, re.IGNORECASE)
            excerpt = f'tool_call {tool_match.group(1)}' if tool_match else content[:80]
        else:
            role = 'unknown'
            excerpt = line.strip()[:80]

        role_totals[role] += 1
        norm = normalize_excerpt(excerpt)
        key = f'{role}:{norm}'
        pattern_totals[key] += 1
        if key not in pattern_examples:
            pattern_examples[key] = excerpt
            ordered_keys.append(key)

    kept = []
    kept.append('Role summary: ' + ', '.join(f'{role} x{count}' for role, count in role_totals.items()))
    for key in ordered_keys[:12]:
        role, _ = key.split(':', 1)
        count = pattern_totals[key]
        example = pattern_examples[key]
        prefix = f'{role} x{count}:' if count > 1 else f'{role}:'
        kept.append(f'{prefix} {example}'[:140])
    if len(ordered_keys) > 12:
        kept.append(f'... {len(ordered_keys) - 12} more grouped patterns omitted ...')

    return {'mode': 'sessions_history', 'kept_lines': len(kept), 'text': '\n'.join(kept), 'strategy': 'role_pattern_grouped', 'unique_patterns': len(ordered_keys)}



def compress_memory_get(text: str) -> dict:
    """
    memory_get / memory_search: keep key hit segments, max 3 per file.
    """
    lines = text.splitlines()
    # Group by file/section markers
    segments = []
    current_file = None
    file_counts = {}
    for line in lines:
        # Detect file path headers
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
    return {'mode': 'memory_get', 'kept_lines': len(segments), 'text': '\n'.join(segments[:60]), 'strategy': 'key_segments_max3'}


def compress_feishu_fetch_doc(text: str) -> dict:
    """
    feishu_fetch_doc: keep h1/h2/h3 headings + first 100 chars under each heading.
    """
    lines = text.splitlines()
    headings = []
    current_heading = None
    current_body = []

    for line in lines:
        m = re.match(r'^(#{1,3})\s+(.+)', line)
        if m:
            # Save previous heading block (first 100 chars of body)
            if current_heading:
                body_excerpt = ' '.join(current_body)[:100]
                headings.append(f'{current_heading}\n{body_excerpt}')
            current_heading = line  # keep full heading line
            current_body = []
        elif current_heading:
            current_body.append(line.strip())
        # else: skip lines before first heading

    if current_heading:
        body_excerpt = ' '.join(current_body)[:100]
        headings.append(f'{current_heading}\n{body_excerpt}')

    return {'mode': 'feishu_fetch_doc', 'kept_lines': len(headings), 'text': '\n'.join(headings), 'strategy': 'headings_only'}


def compress_generic(text: str, max_lines: int = 80) -> dict:
    lines = text.splitlines()
    non_empty = [l for l in lines if l.strip()]
    kept = non_empty[:max_lines]
    return {'mode': 'generic', 'kept_lines': len(kept), 'text': '\n'.join(kept)}


def compress_by_mode(text: str, mode: str) -> dict:
    fns = {
        'git_status': compress_git_status,
        'git_diff': compress_git_diff,
        'find': compress_find,
        'test_output': compress_test_output,
        'read': compress_read,
        'web_fetch': compress_web_fetch,
        'sessions_history': compress_sessions_history,
        'memory_get': compress_memory_get,
        'feishu_fetch_doc': compress_feishu_fetch_doc,
    }
    return fns.get(mode, compress_generic)(text)


# ─── hook entrypoint ─────────────────────────────────────────────────────────

def apply_hook(command: str, raw_output: str) -> dict:
    """
    Main hook function.
    Input:
        command    – the command that was executed (str)
        raw_output – the raw stdout output from that command (str)
    Returns:
        dict with:
            use_compressed: bool
            mode: str
            rule: dict or None
            savings_rate_est: float
            raw_tokens_est: int
            compressed_tokens_est: int
            compressed_text: str (only if use_compressed=True)
            compression_meta: dict
    """
    rules = load_rules()
    mode, rule = infer_mode(command, rules)

    raw_tokens = estimate_tokens(raw_output)
    compressed = compress_by_mode(raw_output, mode)
    compressed_tokens = estimate_tokens(compressed['text'])
    savings = 0 if raw_tokens == 0 else round((raw_tokens - compressed_tokens) / raw_tokens, 4)

    use_compressed = (savings >= 0.15) and (rule is not None)

    return {
        'use_compressed': use_compressed,
        'mode': mode,
        'rule': rule,
        'savings_rate_est': savings,
        'threshold': 0.15,
        'raw_tokens_est': raw_tokens,
        'compressed_tokens_est': compressed_tokens,
        'compressed_text': compressed['text'] if use_compressed else raw_output,
        'compression_meta': compressed,
        'note': 'RTK router hook: post-exec compression decision for Governor routing layer.'
    }


# ─── CLI (self-test) ─────────────────────────────────────────────────────────

if __name__ == '__main__':
    # Demo: python3 rtk_router_hook.py --command "git status" --output "..."
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--command', required=True)
    parser.add_argument('--output', default='', help='Raw output text (or use --output-file)')
    parser.add_argument('--output-file', type=Path, default=None)
    args = parser.parse_args()

    output = args.output
    if args.output_file:
        output = args.output_file.read_text(encoding='utf-8')
    elif not output:
        output = ''

    result = apply_hook(args.command, output)
    print(json.dumps(result, ensure_ascii=False, indent=2))
