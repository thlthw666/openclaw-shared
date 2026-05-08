#!/usr/bin/env python3
import argparse
import json
import os
import re
import subprocess
import sys
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, urlparse

import requests

VIDEO_EXTENSIONS = {
    '.mp4', '.mov', '.mkv', '.avi', '.flv', '.m4v', '.wmv', '.webm', '.ts', '.mpeg', '.mpg'
}


class ResolveError(Exception):
    pass


def is_video_name(name: str) -> bool:
    base = name.lower()
    return any(base.endswith(ext) for ext in VIDEO_EXTENSIONS)


def extract_pwd(url: str) -> Optional[str]:
    query = parse_qs(urlparse(url).query)
    vals = query.get('pwd') or query.get('password')
    return vals[0] if vals else None


def extract_surl(url: str) -> str:
    parsed = urlparse(url)
    m = re.search(r'/s/1([A-Za-z0-9_-]+)', parsed.path)
    if not m:
        raise ResolveError(f'Unsupported Baidu share URL path: {parsed.path}')
    return m.group(1)


def fetch_share_page(session: requests.Session, share_url: str) -> str:
    resp = session.get(
        share_url,
        headers={'User-Agent': 'Mozilla/5.0'},
        allow_redirects=True,
        timeout=20,
    )
    resp.raise_for_status()
    return resp.text


def parse_share_meta(html: str) -> Dict[str, str]:
    shareid = re.search(r'shareid[:=]["\']?(\d+)', html)
    share_uk = re.search(r'share_uk[:=]["\']?(\d+)', html)
    title = re.search(r'"title":"([^"]+)"', html)
    if not shareid or not share_uk:
        raise ResolveError('Unable to parse share metadata (shareid/share_uk) from share page')
    return {
        'shareid': shareid.group(1),
        'share_uk': share_uk.group(1),
        'title': title.group(1).encode('utf-8').decode('unicode_escape') if title else '',
    }


def verify_share(session: requests.Session, surl: str, pwd: Optional[str]) -> None:
    if not pwd:
        return
    headers = {
        'User-Agent': 'Mozilla/5.0',
        'Referer': f'https://pan.baidu.com/share/init?surl={surl}',
    }
    resp = session.post(
        'https://pan.baidu.com/share/verify',
        params={'surl': surl},
        data={'pwd': pwd, 'vcode': '', 'vcode_str': ''},
        headers=headers,
        timeout=20,
    )
    resp.raise_for_status()
    data = resp.json()
    if data.get('errno') != 0:
        raise ResolveError(f'Share password verification failed: errno={data.get("errno")}, msg={data.get("err_msg") or data.get("show_msg")}')


def list_share_dir(session: requests.Session, shareid: str, share_uk: str, dir_path: Optional[str] = None) -> Dict[str, Any]:
    params: Dict[str, Any] = {
        'shareid': shareid,
        'uk': share_uk,
        'page': 1,
        'num': 100,
        'order': 'name',
        'desc': 0,
    }
    if dir_path:
        params['dir'] = dir_path
    else:
        params['root'] = 1
    resp = session.get(
        'https://pan.baidu.com/share/list',
        params=params,
        headers={'User-Agent': 'Mozilla/5.0'},
        timeout=20,
    )
    resp.raise_for_status()
    data = resp.json()
    if data.get('errno') != 0:
        raise ResolveError(f'Share list failed: errno={data.get("errno")}, msg={data.get("show_msg") or data.get("errmsg")}')
    return data


def normalize_share_item(item: Dict[str, Any]) -> Dict[str, Any]:
    name = item.get('server_filename', '')
    path = item.get('path', '')
    is_dir = str(item.get('isdir', '0')) == '1'
    size = int(item.get('size') or 0)
    return {
        'name': name,
        'path': path,
        'is_dir': is_dir,
        'size': size,
        'fs_id': str(item.get('fs_id', '')),
        'category': str(item.get('category', '')),
        'is_video_candidate': (not is_dir) and is_video_name(name),
        'raw': item,
    }


def probe_share(share_url: str, pwd: Optional[str], recursive: bool = False) -> Dict[str, Any]:
    session = requests.Session()
    html = fetch_share_page(session, share_url)
    meta = parse_share_meta(html)
    surl = extract_surl(share_url)
    verify_share(session, surl, pwd or extract_pwd(share_url))

    queue: List[Optional[str]] = [None]
    entries: List[Dict[str, Any]] = []
    while queue:
        dir_path = queue.pop(0)
        data = list_share_dir(session, meta['shareid'], meta['share_uk'], dir_path)
        for item in data.get('list', []):
            normalized = normalize_share_item(item)
            entries.append(normalized)
            if recursive and normalized['is_dir']:
                queue.append(normalized['path'])

    video_candidates = [e for e in entries if e['is_video_candidate']]
    return {
        'source_type': 'share_link',
        'share_url': share_url,
        'shareid': meta['shareid'],
        'share_uk': meta['share_uk'],
        'title': meta['title'],
        'entry_count': len(entries),
        'video_candidate_count': len(video_candidates),
        'entries': entries,
        'video_candidates': video_candidates,
    }


def run_bdpan_json(args: List[str]) -> Any:
    env = os.environ.copy()
    env['PATH'] = f"{os.path.expanduser('~/.local/bin')}:{env.get('PATH', '')}"
    proc = subprocess.run(args, capture_output=True, text=True, env=env)
    if proc.returncode != 0:
        raise ResolveError(proc.stderr.strip() or proc.stdout.strip() or f'Command failed: {args}')
    text = proc.stdout.strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {'raw_stdout': text}


def probe_remote_path(remote_path: str) -> Dict[str, Any]:
    data = run_bdpan_json(['bdpan', 'ls', '--json', remote_path])
    entries = data if isinstance(data, list) else data.get('list', []) if isinstance(data, dict) else []
    normalized_entries: List[Dict[str, Any]] = []
    for item in entries:
        name = item.get('name') or item.get('server_filename') or os.path.basename(item.get('path', ''))
        is_dir = bool(item.get('is_dir')) if 'is_dir' in item else str(item.get('isdir', '0')) == '1'
        normalized_entries.append({
            'name': name,
            'path': item.get('path', remote_path),
            'is_dir': is_dir,
            'size': int(item.get('size') or 0),
            'is_video_candidate': (not is_dir) and is_video_name(name),
            'raw': item,
        })
    return {
        'source_type': 'remote_path',
        'remote_path': remote_path,
        'entry_count': len(normalized_entries),
        'video_candidate_count': sum(1 for e in normalized_entries if e['is_video_candidate']),
        'entries': normalized_entries,
        'video_candidates': [e for e in normalized_entries if e['is_video_candidate']],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description='Resolve Baidu Netdisk source metadata for bdpan-video-summary MVP.')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--share-url', help='Baidu share URL')
    group.add_argument('--remote-path', help='Logged-in bdpan remote path')
    parser.add_argument('--pwd', help='Share password, if needed')
    parser.add_argument('--recursive', action='store_true', help='Recursively walk share directories')
    args = parser.parse_args()

    try:
        if args.share_url:
            result = probe_share(args.share_url, args.pwd, recursive=args.recursive)
        else:
            result = probe_remote_path(args.remote_path)
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')
        return 0
    except Exception as exc:
        error = {'ok': False, 'error': str(exc)}
        json.dump(error, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
