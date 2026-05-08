#!/usr/bin/env python3
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from delivery_template import build_single_video_delivery

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / 'fixtures'
RENDER_BUNDLE = ROOT / 'scripts' / 'render_course_bundle.py'


def load_fixture(name: str):
    return json.loads((FIXTURES / name).read_text(encoding='utf-8'))


def assert_contains(text: str, needle: str, message: str):
    if needle not in text:
        raise RuntimeError(message)


def assert_not_contains(text: str, needle: str, message: str):
    if needle in text:
        raise RuntimeError(message)


def main() -> int:
    single = {k: v for k, v in load_fixture('lesson_result_6-1.json').items() if k != 'ok'}
    clean = build_single_video_delivery(single, chunk_size=1800, delivery_style='clean', include_raw_transcript=False)
    audit = build_single_video_delivery(single, chunk_size=1800, delivery_style='audit', include_raw_transcript=False)

    clean_md = clean['markdown']
    audit_md = audit['markdown']
    assert_contains(clean_md, '## 交付摘要', 'single clean template missing delivery summary section')
    assert_contains(clean_md, '## 核心内容摘要', 'single clean template missing normalized summary section')
    assert_contains(clean_md, '## 结构化大纲', 'single clean template missing outline section')
    assert_contains(clean_md, '## 关键观点', 'single clean template missing key points section')
    assert_contains(clean_md, '## 转写整理', 'single clean template missing polished transcript section')
    assert_not_contains(clean_md, '## 审校附录', 'single clean template leaked audit section')
    assert_contains(audit_md, '## 审校附录', 'single audit template missing audit appendix')

    temp_root = Path(tempfile.mkdtemp(prefix='bdpan-delivery-template-smoke-'))
    bundle_out = temp_root / 'bundle.json'
    cmd = [
        sys.executable,
        str(RENDER_BUNDLE),
        '--bundle-title',
        '6-9课',
        '--result-json',
        str(FIXTURES / 'lesson_result_6-1.json'),
        '--result-json',
        str(FIXTURES / 'lesson_result_6-2.json'),
        '--bundle-summary-file',
        str(FIXTURES / 'bundle_summary_6x.md'),
        '--delivery-style',
        'audit',
        '--gap-note',
        '仍缺跨课手工点评时，可在综合结论区继续追加。',
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f'bundle renderer failed: {proc.stdout}\n{proc.stderr}')
    bundle_out.write_text(proc.stdout, encoding='utf-8')
    bundle = json.loads(proc.stdout)
    bundle_md = bundle['delivery']['markdown']

    assert_contains(bundle_md, '## 课程导航', 'bundle template missing course navigation')
    assert_contains(bundle_md, '## 分课整理', 'bundle template missing per-lesson container')
    assert_contains(bundle_md, '### 第1讲｜6-1 认知升级与外挂大脑导论.mp4', 'bundle template missing first lesson heading')
    assert_contains(bundle_md, '#### 审校附录', 'bundle audit template missing lesson audit appendix')
    assert_contains(bundle_md, '## 附录：交付契约', 'bundle template missing contract appendix')
    assert_contains(bundle['delivery']['template_name'], 'bdpan_course_bundle_v1', 'bundle template name drifted')

    result = {
        'ok': True,
        'single_clean_chunk_count': clean['chunk_count'],
        'single_audit_chunk_count': audit['chunk_count'],
        'bundle_lesson_count': bundle['delivery']['lesson_count'],
        'bundle_doc_title': bundle['delivery']['doc_title'],
        'bundle_output': str(bundle_out),
    }
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write('\n')
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception as exc:
        json.dump({'ok': False, 'error': str(exc)}, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')
        raise SystemExit(1)
