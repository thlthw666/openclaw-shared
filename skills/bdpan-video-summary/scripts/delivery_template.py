#!/usr/bin/env python3
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_CHUNK_SIZE = 6000
CONTRACT_PATH = Path(__file__).resolve().parent.parent / 'templates' / 'delivery_contract.json'

SUMMARY_ALIASES = {
    'summary': ['核心内容摘要', '内容摘要', '摘要'],
    'outline': ['结构化大纲', '结构化整理', '大纲', '课程结构'],
    'key_points': ['关键观点', '核心观点', '关键要点', '要点'],
    'action_items': ['行动建议', '建议动作', '下一步建议', '建议'],
}


def load_delivery_contract() -> Dict[str, Any]:
    return json.loads(CONTRACT_PATH.read_text(encoding='utf-8'))


def get_template_contract(template_name: str) -> Dict[str, Any]:
    contract = load_delivery_contract()
    templates = contract.get('templates') or {}
    if template_name not in templates:
        raise KeyError(f'unknown delivery template: {template_name}')
    return {
        'contract_version': contract.get('version'),
        'template_name': template_name,
        **templates[template_name],
    }


def normalize_heading_text(line: str) -> str:
    text = line.strip()
    text = re.sub(r'^#+\s*', '', text)
    text = text.strip('*').strip()
    text = text.replace('：', ':')
    text = re.sub(r'^[\d一二三四五六七八九十零\s\-\._、()（）]+', '', text)
    return text.strip()


INTRO_PATTERNS = [
    re.compile(r'^好的[，。,！!]?.*结构化总结', re.I),
    re.compile(r'^以下是.*结构化总结', re.I),
    re.compile(r'^这是.*整理', re.I),
    re.compile(r'^根据.*整理', re.I),
]


def should_skip_intro_line(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return False
    return any(pattern.search(stripped) for pattern in INTRO_PATTERNS)


SECTION_KEYS = list(SUMMARY_ALIASES.keys())


def detect_summary_section(line: str) -> Optional[str]:
    heading = normalize_heading_text(line)
    if not heading:
        return None
    for key, aliases in SUMMARY_ALIASES.items():
        if any(alias in heading for alias in aliases):
            return key
    return None


HEADING_LIKE_RE = re.compile(r'^(#+\s+|\*\*.+\*\*\s*$|[\d一二三四五六七八九十]+[\)）\.、].+)')


def parse_summary_sections(summary_md: str) -> Dict[str, str]:
    sections: Dict[str, List[str]] = {key: [] for key in SECTION_KEYS}
    current_key = 'summary'
    saw_explicit_section = False

    for raw_line in summary_md.splitlines():
        line = raw_line.rstrip()
        if should_skip_intro_line(line):
            continue
        detected = detect_summary_section(line) if HEADING_LIKE_RE.match(line.strip()) else None
        if detected:
            current_key = detected
            saw_explicit_section = True
            continue
        sections[current_key].append(line)

    cleaned: Dict[str, str] = {}
    for key, lines in sections.items():
        text = '\n'.join(lines).strip()
        if text:
            cleaned[key] = text

    if not saw_explicit_section and summary_md.strip():
        fallback = '\n'.join(line for line in summary_md.splitlines() if not should_skip_intro_line(line)).strip()
        if fallback:
            cleaned = {'summary': fallback}

    return cleaned


def render_callout(text: str) -> str:
    return '<callout emoji="✅" background-color="light-green">\n' + text.strip() + '\n</callout>'


def extract_title(result: Dict[str, Any]) -> str:
    source = result.get('source') or {}
    return source.get('title') or source.get('selected_name') or '未命名视频'


def render_video_info(result: Dict[str, Any], heading_level: int = 2) -> str:
    source = result.get('source') or {}
    staging = result.get('staging') or {}
    raw = result.get('transcript_raw') or {}
    asr = result.get('asr') or {}

    lines = [
        f"{'#' * heading_level} 视频信息",
        f"- 标题：{extract_title(result)}",
        f"- 来源类型：{source.get('source_type', 'unknown')}",
        f"- 处理模式：{staging.get('staging_mode', 'unknown')}",
        f"- 持久化本地视频副本：{staging.get('persistent_local_video_copy', 'unknown')}",
        f"- ASR 模型：{raw.get('model', 'unknown')}",
    ]
    if asr.get('quality_preset'):
        lines.append(f"- ASR 档位：{asr.get('quality_preset')}")
    if raw.get('beam_size'):
        lines.append(f"- Beam Size：{raw.get('beam_size')}")
    if raw.get('compute_type'):
        lines.append(f"- Compute Type：{raw.get('compute_type')}")
    if source.get('stream_type'):
        lines.append(f"- 流类型：{source.get('stream_type')}")
    if source.get('segment_count'):
        lines.append(f"- 分段数：{source.get('segment_count')}")
    return '\n'.join(lines)


def render_markdown_section(heading: str, body: str, heading_level: int = 2) -> Optional[str]:
    body = (body or '').strip()
    if not body:
        return None
    return f"{'#' * heading_level} {heading}\n\n{body}"


def render_change_notes(change_notes: List[Any], heading_level: int = 2) -> Optional[str]:
    rendered_notes: List[str] = []
    for item in change_notes or []:
        if isinstance(item, dict):
            original = str(item.get('original', '')).strip()
            corrected = str(item.get('corrected', '')).strip()
            reason = str(item.get('reason', '')).strip()
            line = ''
            if original or corrected:
                line = f'“{original}” -> “{corrected}”'
            if reason:
                line = f'{line}：{reason}' if line else reason
            rendered_notes.append(line or json.dumps(item, ensure_ascii=False))
        else:
            rendered_notes.append(str(item).strip())
    rendered_notes = [item for item in rendered_notes if item]
    if not rendered_notes:
        return None
    body = '\n'.join(f'- {item}' for item in rendered_notes)
    return f"{'#' * heading_level} 审校附录\n\n{body}"


def render_contract_appendix(template: Dict[str, Any], heading_level: int = 2) -> str:
    boundary = template.get('clean_audit_boundary') or {}
    clean = boundary.get('clean') or {}
    audit = boundary.get('audit') or {}
    lines = [
        f"{'#' * heading_level} 附录：交付契约",
        '',
        f"- 模板：`{template.get('template_name')}`",
        f"- 合约版本：`{template.get('contract_version')}`",
        f"- Clean：{clean.get('notes', '未定义')}",
        f"- Audit：{audit.get('notes', '未定义')}",
        '- 规则：audit 允许展示纠错轨迹；原始 ASR 只在显式开启时附上。',
    ]
    return '\n'.join(lines)


def split_markdown_chunks(markdown: str, chunk_size: int = DEFAULT_CHUNK_SIZE) -> List[str]:
    if len(markdown) <= chunk_size:
        return [markdown]
    chunks: List[str] = []
    current = ''
    for section in markdown.split('\n\n---\n\n'):
        block = section if not current else f'\n\n---\n\n{section}'
        if not current:
            current = section
            continue
        if len(current) + len(block) <= chunk_size:
            current += block
            continue
        chunks.append(current)
        current = section
    if current:
        chunks.append(current)

    refined: List[str] = []
    for chunk in chunks:
        if len(chunk) <= chunk_size:
            refined.append(chunk)
            continue
        lines = chunk.splitlines(keepends=True)
        cur = ''
        for line in lines:
            if cur and len(cur) + len(line) > chunk_size:
                refined.append(cur.rstrip())
                cur = line
            else:
                cur += line
        if cur:
            refined.append(cur.rstrip())
    return refined


def build_feishu_delivery_plan(doc_title: str, create_markdown: str, append_chunks: List[str]) -> Dict[str, Any]:
    steps: List[Dict[str, Any]] = [
        {
            'id': 'create_doc',
            'tool': 'feishu_create_doc',
            'params': {
                'title': doc_title,
                'markdown': create_markdown,
            },
            'produces': ['doc_id', 'doc_url'],
        }
    ]
    for idx, chunk in enumerate(append_chunks, start=1):
        steps.append(
            {
                'id': f'append_{idx}',
                'tool': 'feishu_update_doc',
                'doc_id_from': 'create_doc.doc_id',
                'params': {
                    'mode': 'append',
                    'markdown': chunk,
                },
            }
        )
    return {
        'version': 1,
        'doc_title': doc_title,
        'step_count': len(steps),
        'steps': steps,
    }


def build_delivery_payload(markdown: str, doc_title: str, template_name: str, chunk_size: int, delivery_style: str, include_raw_transcript: bool) -> Dict[str, Any]:
    template = get_template_contract(template_name)
    chunks = split_markdown_chunks(markdown, chunk_size=chunk_size)
    create_markdown = chunks[0] if chunks else ''
    append_chunks = chunks[1:] if len(chunks) > 1 else []
    return {
        'markdown': markdown,
        'chunk_size': chunk_size,
        'chunk_count': len(chunks),
        'chunks': chunks,
        'doc_title': doc_title,
        'create_markdown': create_markdown,
        'append_chunks': append_chunks,
        'includes_raw_transcript': include_raw_transcript,
        'delivery_style': delivery_style,
        'template_name': template_name,
        'template_contract': template,
        'feishu_plan': build_feishu_delivery_plan(doc_title, create_markdown, append_chunks),
    }


def build_single_video_markdown(result: Dict[str, Any], include_raw_transcript: bool = False, delivery_style: str = 'clean') -> str:
    template = get_template_contract('bdpan_single_video_v1')
    polished = result.get('transcript_polished') or {}
    raw = result.get('transcript_raw') or {}
    summary = result.get('summary') or {}
    parsed_summary = parse_summary_sections(summary.get('summary_markdown', '').strip())

    parts: List[str] = [render_callout(template.get('callout', ''))]
    parts.append(render_markdown_section('交付摘要', f"- 文档模板：`{template['template_name']}`\n- 交付样式：`{delivery_style}`\n- 视频标题：{extract_title(result)}", heading_level=2))
    parts.append(render_video_info(result, heading_level=2))
    parts.append(render_markdown_section('核心内容摘要', parsed_summary.get('summary', ''), heading_level=2))
    parts.append(render_markdown_section('结构化大纲', parsed_summary.get('outline', ''), heading_level=2))
    parts.append(render_markdown_section('关键观点', parsed_summary.get('key_points', ''), heading_level=2))
    parts.append(render_markdown_section('行动建议', parsed_summary.get('action_items', ''), heading_level=2))
    transcript_body = (polished.get('polished_text') or raw.get('text') or '').strip()
    parts.append(render_markdown_section('转写整理', transcript_body, heading_level=2))
    if delivery_style == 'audit':
        parts.append(render_change_notes(polished.get('change_notes') or [], heading_level=2))
    if include_raw_transcript:
        parts.append(render_markdown_section('原始 ASR 转写', (raw.get('text') or '').strip(), heading_level=2))
    parts.append(render_contract_appendix(template, heading_level=2))
    return '\n\n---\n\n'.join(part for part in parts if part).strip() + '\n'


def build_single_video_delivery(result: Dict[str, Any], chunk_size: int, include_raw_transcript: bool = False, delivery_style: str = 'clean') -> Dict[str, Any]:
    markdown = build_single_video_markdown(result, include_raw_transcript=include_raw_transcript, delivery_style=delivery_style)
    title = extract_title(result)
    template = get_template_contract('bdpan_single_video_v1')
    doc_title = template.get('doc_title_pattern', '{source_title}').format(source_title=title)
    delivery = build_delivery_payload(markdown, doc_title, 'bdpan_single_video_v1', chunk_size, delivery_style, include_raw_transcript)
    delivery['title'] = title
    return delivery


def build_course_bundle_markdown(
    bundle_title: str,
    lesson_results: List[Dict[str, Any]],
    *,
    delivery_style: str = 'clean',
    include_raw_transcript: bool = False,
    bundle_summary_markdown: str = '',
    gap_notes: Optional[List[str]] = None,
) -> str:
    template = get_template_contract('bdpan_course_bundle_v1')
    gap_notes = gap_notes or []
    rendered_lessons: List[str] = []
    lesson_titles: List[str] = []

    for idx, lesson in enumerate(lesson_results, start=1):
        lesson_title = extract_title(lesson)
        lesson_titles.append(lesson_title)
        parsed_summary = parse_summary_sections(((lesson.get('summary') or {}).get('summary_markdown') or '').strip())
        polished = lesson.get('transcript_polished') or {}
        raw = lesson.get('transcript_raw') or {}
        blocks: List[str] = [f"### 第{idx}讲｜{lesson_title}"]
        blocks.append(render_video_info(lesson, heading_level=4))
        blocks.append(render_markdown_section('核心内容摘要', parsed_summary.get('summary', ''), heading_level=4))
        blocks.append(render_markdown_section('结构化大纲', parsed_summary.get('outline', ''), heading_level=4))
        blocks.append(render_markdown_section('关键观点', parsed_summary.get('key_points', ''), heading_level=4))
        blocks.append(render_markdown_section('行动建议', parsed_summary.get('action_items', ''), heading_level=4))
        transcript_body = (polished.get('polished_text') or raw.get('text') or '').strip()
        blocks.append(render_markdown_section('转写整理', transcript_body, heading_level=4))
        if delivery_style == 'audit':
            blocks.append(render_change_notes(polished.get('change_notes') or [], heading_level=4))
        if include_raw_transcript:
            blocks.append(render_markdown_section('原始 ASR 转写', (raw.get('text') or '').strip(), heading_level=4))
        rendered_lessons.append('\n\n'.join(block for block in blocks if block))

    navigation = '\n'.join(f'- 第{idx}讲：{title}' for idx, title in enumerate(lesson_titles, start=1))
    summary_body = bundle_summary_markdown.strip() or (
        f'- 已纳入课程数：{len(lesson_results)}\n'
        f'- 交付样式：`{delivery_style}`\n'
        '- 说明：如需跨课综合洞察，可在此区块追加人工/模型生成的综合结论。'
    )
    gap_body = '\n'.join(f'- {note}' for note in gap_notes) if gap_notes else '- 当前无额外缺口；如后续补充课程，可沿用同一模板继续追加。'

    parts: List[str] = [render_callout(template.get('callout', ''))]
    parts.append(render_markdown_section('交付摘要', f"- 文档模板：`{template['template_name']}`\n- 合辑标题：{bundle_title}\n- 课程数量：{len(lesson_results)}\n- 交付样式：`{delivery_style}`", heading_level=2))
    parts.append(render_markdown_section('处理范围', f"- 覆盖课次：{', '.join(lesson_titles) if lesson_titles else '无'}\n- 来源：百度网盘分享 / 远程路径\n- 约束：clean 默认不展示审校轨迹，audit 可展示主要纠错点。", heading_level=2))
    parts.append(render_markdown_section('课程导航', navigation, heading_level=2))
    parts.append(render_markdown_section('综合结论', summary_body, heading_level=2))
    parts.append('## 分课整理\n\n' + '\n\n---\n\n'.join(rendered_lessons))
    parts.append(render_markdown_section('风险与待补充', gap_body, heading_level=2))
    parts.append(render_contract_appendix(template, heading_level=2))
    return '\n\n---\n\n'.join(part for part in parts if part).strip() + '\n'


def build_course_bundle_delivery(
    bundle_title: str,
    lesson_results: List[Dict[str, Any]],
    *,
    chunk_size: int,
    delivery_style: str = 'clean',
    include_raw_transcript: bool = False,
    bundle_summary_markdown: str = '',
    gap_notes: Optional[List[str]] = None,
) -> Dict[str, Any]:
    markdown = build_course_bundle_markdown(
        bundle_title,
        lesson_results,
        delivery_style=delivery_style,
        include_raw_transcript=include_raw_transcript,
        bundle_summary_markdown=bundle_summary_markdown,
        gap_notes=gap_notes,
    )
    template = get_template_contract('bdpan_course_bundle_v1')
    doc_title = template.get('doc_title_pattern', '{bundle_title}').format(bundle_title=bundle_title)
    delivery = build_delivery_payload(markdown, doc_title, 'bdpan_course_bundle_v1', chunk_size, delivery_style, include_raw_transcript)
    delivery['title'] = bundle_title
    delivery['lesson_count'] = len(lesson_results)
    return delivery
