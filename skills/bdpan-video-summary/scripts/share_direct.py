#!/usr/bin/env python3
import argparse
import json
import sys
from typing import Any, Dict, Optional

import requests

from resolve_source import extract_pwd, extract_surl, probe_share


class ShareDirectError(Exception):
    pass


USER_AGENT = 'Mozilla/5.0'
PAN_BASE = 'https://pan.baidu.com'


def build_verified_session(share_url: str, pwd: Optional[str]) -> requests.Session:
    session = requests.Session()
    surl = extract_surl(share_url)
    effective_pwd = pwd or extract_pwd(share_url)
    if effective_pwd:
        resp = session.post(
            f'{PAN_BASE}/share/verify',
            params={'surl': surl},
            data={'pwd': effective_pwd, 'vcode': 'null', 'vcode_str': 'null'},
            headers={'User-Agent': USER_AGENT, 'Referer': share_url},
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get('errno') != 0:
            raise ShareDirectError(
                f'share verify failed: errno={data.get("errno")}, msg={data.get("err_msg") or data.get("show_msg")}'
            )
    return session


def fetch_sign_timestamp(session: requests.Session, share_url: str) -> Dict[str, Any]:
    feature_surl = '1' + extract_surl(share_url)
    resp = session.get(
        f'{PAN_BASE}/share/tplconfig',
        params={'surl': feature_surl, 'fields': 'sign,timestamp', 'view_mode': 1},
        headers={'User-Agent': USER_AGENT, 'Referer': share_url},
        timeout=20,
    )
    resp.raise_for_status()
    data = resp.json()
    if data.get('errno') != 0:
        raise ShareDirectError(
            f'tplconfig failed: errno={data.get("errno")}, msg={data.get("errmsg") or data.get("show_msg")}'
        )
    payload = data.get('data') or {}
    if 'sign' not in payload or 'timestamp' not in payload:
        raise ShareDirectError('tplconfig succeeded but sign/timestamp were missing')
    return payload


def select_video_candidate(source_meta: Dict[str, Any], selected_share_path: Optional[str], selected_fs_id: Optional[str]) -> Dict[str, Any]:
    candidates = source_meta.get('video_candidates') or []
    if selected_fs_id:
        for item in candidates:
            if str(item.get('fs_id')) == str(selected_fs_id):
                return item
        raise ShareDirectError(f'No video candidate matched fs_id={selected_fs_id}')
    if selected_share_path:
        for item in candidates:
            if item.get('path') == selected_share_path:
                return item
        raise ShareDirectError(f'No video candidate matched path={selected_share_path}')
    if len(candidates) == 1:
        return candidates[0]
    raise ShareDirectError('Multiple video candidates found; pass --selected-share-path or --selected-fs-id')


def parse_m3u8_segments(playlist: str) -> list[Dict[str, Any]]:
    segments: list[Dict[str, Any]] = []
    pending_duration: Optional[float] = None
    for raw in playlist.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith('#EXTINF:'):
            try:
                pending_duration = float(line.split(':', 1)[1].split(',', 1)[0])
            except Exception:
                pending_duration = None
            continue
        if line.startswith('#'):
            continue
        segments.append({'url': line, 'duration': pending_duration})
        pending_duration = None
    return segments


def fetch_m3u8(session: requests.Session, share_url: str, shareid: str, share_uk: str, fs_id: str, stream_type: str) -> Dict[str, Any]:
    tpl = fetch_sign_timestamp(session, share_url)
    params = {
        'channel': 'chunlei',
        'uk': share_uk,
        'fid': fs_id,
        'sign': tpl['sign'],
        'timestamp': tpl['timestamp'],
        'shareid': shareid,
        'type': stream_type,
        'vip': '0',
    }
    resp = session.get(
        f'{PAN_BASE}/share/streaming',
        params=params,
        headers={'User-Agent': USER_AGENT, 'Referer': share_url},
        timeout=20,
    )
    resp.raise_for_status()
    content_type = resp.headers.get('content-type', '')
    if 'mpegurl' not in content_type.lower() and not resp.text.lstrip().startswith('#EXTM3U'):
        raise ShareDirectError(f'streaming did not return m3u8: {resp.text[:300]}')
    playlist = resp.text
    segments = parse_m3u8_segments(playlist)
    if not segments:
        raise ShareDirectError('m3u8 returned successfully but no segment URLs were found')
    return {
        'sign': tpl['sign'],
        'timestamp': tpl['timestamp'],
        'streaming_url': resp.url,
        'playlist_text': playlist,
        'segment_count': len(segments),
        'first_segment_url': segments[0]['url'],
        'segment_urls': [seg['url'] for seg in segments],
        'segments': segments,
    }


def resolve_share_direct(
    share_url: str,
    pwd: Optional[str],
    selected_share_path: Optional[str] = None,
    selected_fs_id: Optional[str] = None,
    stream_type: str = 'M3U8_AUTO_480',
) -> Dict[str, Any]:
    source_meta = probe_share(share_url, pwd, recursive=True)
    selected = select_video_candidate(source_meta, selected_share_path, selected_fs_id)
    session = build_verified_session(share_url, pwd)
    stream_meta = fetch_m3u8(
        session=session,
        share_url=share_url,
        shareid=source_meta['shareid'],
        share_uk=source_meta['share_uk'],
        fs_id=selected['fs_id'],
        stream_type=stream_type,
    )
    return {
        'source_type': 'share_direct',
        'share_url': share_url,
        'title': source_meta.get('title'),
        'shareid': source_meta['shareid'],
        'share_uk': source_meta['share_uk'],
        'selected_path': selected['path'],
        'selected_name': selected['name'],
        'selected_fs_id': selected['fs_id'],
        'stream_type': stream_type,
        **stream_meta,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description='Resolve a short-lived readable media stream from a Baidu share video')
    parser.add_argument('--share-url', required=True)
    parser.add_argument('--pwd')
    parser.add_argument('--selected-share-path')
    parser.add_argument('--selected-fs-id')
    parser.add_argument('--stream-type', default='M3U8_AUTO_480')
    parser.add_argument('--include-playlist', action='store_true')
    parser.add_argument('--include-segments', action='store_true')
    args = parser.parse_args()

    try:
        result = resolve_share_direct(
            share_url=args.share_url,
            pwd=args.pwd,
            selected_share_path=args.selected_share_path,
            selected_fs_id=args.selected_fs_id,
            stream_type=args.stream_type,
        )
        if not args.include_playlist:
            result.pop('playlist_text', None)
        if not args.include_segments:
            result.pop('segments', None)
            result.pop('segment_urls', None)
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')
        return 0
    except Exception as exc:
        json.dump({'ok': False, 'error': str(exc)}, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
