#!/usr/bin/env python3
import argparse
import json
import re
import sys
from pathlib import Path

DELIVERY_VERSION = "subagent-delivery-plan-v1"
DEFAULT_CHUNK_SIZE = 6000
REPORT_KEYWORDS = [
    "报告",
    "盘点",
    "复盘",
    "总结",
    "分析",
    "研究",
    "交付",
    "inventory",
    "report",
    "review",
    "retro",
    "summary",
    "analysis",
    "long-form",
]


def load_json(path_str: str):
    return json.loads(Path(path_str).resolve().read_text(encoding="utf-8"))


def save_json(path_str: str, payload: dict):
    path = Path(path_str).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def normalize_text(value: str | None) -> str:
    return re.sub(r"\s+", " ", (value or "")).strip()


def strip_agent_prefix(title: str | None) -> str:
    text = (title or "").strip()
    if text.startswith("@") and ":" in text:
        return text.split(":", 1)[1].strip()
    return text


def build_search_haystack(*parts: str | None) -> str:
    return " ".join(normalize_text(part).lower() for part in parts if part)


def is_report_like(*parts: str | None) -> tuple[bool, str]:
    haystack = build_search_haystack(*parts)
    for keyword in REPORT_KEYWORDS:
        if keyword.lower() in haystack:
            return True, f"matched keyword: {keyword}"
    return False, "no report-like keyword matched"


HEADING_RE = re.compile(r"^#+\s+")


def ensure_markdown_heading(text: str, heading: str) -> str:
    body = (text or "").strip()
    if not body:
        return ""
    if HEADING_RE.match(body):
        return body
    return f"## {heading}\n\n{body}"


def render_markdown(doc_title: str, summary: str, body: str, *, title: str | None = None, goal: str | None = None) -> str:
    parts = [f"# {doc_title}"]
    if title or goal:
        overview_lines = []
        if title:
            overview_lines.append(f"- 任务：{title}")
        if goal:
            overview_lines.append(f"- 目标：{goal}")
        if overview_lines:
            parts.append("## 任务概览\n\n" + "\n".join(overview_lines))
    summary_md = ensure_markdown_heading(summary, "交付摘要")
    if summary_md:
        parts.append(summary_md)
    body_md = ensure_markdown_heading(body, "详细内容")
    if body_md:
        parts.append(body_md)
    return "\n\n---\n\n".join(part for part in parts if part).strip() + "\n"


def split_markdown_chunks(markdown: str, chunk_size: int = DEFAULT_CHUNK_SIZE):
    markdown = (markdown or "").strip()
    if not markdown:
        return []
    if len(markdown) <= chunk_size:
        return [markdown]

    chunks = []
    current = ""
    for block in markdown.split("\n\n---\n\n"):
        candidate = block if not current else f"\n\n---\n\n{block}"
        if not current:
            current = block
            continue
        if len(current) + len(candidate) <= chunk_size:
            current += candidate
            continue
        chunks.append(current)
        current = block
    if current:
        chunks.append(current)

    refined = []
    for chunk in chunks:
        if len(chunk) <= chunk_size:
            refined.append(chunk)
            continue
        buffer = ""
        for line in chunk.splitlines(keepends=True):
            if buffer and len(buffer) + len(line) > chunk_size:
                refined.append(buffer.rstrip())
                buffer = line
            else:
                buffer += line
        if buffer:
            refined.append(buffer.rstrip())
    return refined


def build_feishu_plan(doc_title: str, chunks: list[str]):
    if not chunks:
        return None
    steps = [
        {
            "id": "create_doc",
            "tool": "feishu_create_doc",
            "params": {
                "title": doc_title,
                "markdown": chunks[0],
            },
            "produces": ["doc_id", "doc_url"],
        }
    ]
    for idx, chunk in enumerate(chunks[1:], start=1):
        steps.append(
            {
                "id": f"append_{idx}",
                "tool": "feishu_update_doc",
                "doc_id_from": "create_doc.doc_id",
                "params": {
                    "mode": "append",
                    "markdown": chunk,
                },
            }
        )
    return {
        "version": 1,
        "doc_title": doc_title,
        "step_count": len(steps),
        "steps": steps,
    }


def derive_delivery_state_path(launcher_state_path: Path | None):
    if launcher_state_path is None:
        return None
    stem = launcher_state_path.stem.replace("launcher-state", "delivery-state")
    if stem == launcher_state_path.stem:
        stem = f"{launcher_state_path.stem}-delivery"
    return launcher_state_path.with_name(f"{stem}.json")


def build_runner_command_template(launcher_state_path: Path | None, delivery_state_path: Path | None):
    parts = [
        "python3 skills/orchestration-frontdoor/scripts/subagent_delivery_plan.py",
    ]
    if launcher_state_path:
        parts.extend(["--launcher-state", f"'{launcher_state_path}'"])
    parts.extend([
        "--body-file", "'<result-markdown-path>'",
        "--summary", "'<summary>'",
        "--write-json", f"'{delivery_state_path}'" if delivery_state_path else "'<delivery-state-path>'",
    ])
    return " ".join(parts)


def build_delivery_contract(*, title: str | None, goal: str | None, summary: str | None = None, body: str | None = None, launcher_state_path: str | None = None, doc_title: str | None = None, chunk_size: int = DEFAULT_CHUNK_SIZE):
    report_like, reason = is_report_like(title, goal, summary, body)
    launcher_path = Path(launcher_state_path).resolve() if launcher_state_path else None
    delivery_state_path = derive_delivery_state_path(launcher_path)
    clean_title = strip_agent_prefix(title) or "后台交付"
    resolved_doc_title = (doc_title or f"交付｜{clean_title}").strip()

    markdown = None
    chunks = []
    feishu_plan = None
    if report_like and body:
        markdown = render_markdown(resolved_doc_title, summary or "", body, title=clean_title, goal=goal)
        chunks = split_markdown_chunks(markdown, chunk_size=chunk_size)
        feishu_plan = build_feishu_plan(resolved_doc_title, chunks)

    return {
        "ok": True,
        "delivery_version": DELIVERY_VERSION,
        "task_title": title,
        "goal": goal,
        "delivery_kind": "feishu_doc_first" if report_like else "chat_reply_first",
        "report_like": report_like,
        "reason": reason,
        "doc_title": resolved_doc_title if report_like else None,
        "reply_contract": {
            "prefer": "doc_url_first" if report_like else "chat_excerpt_first",
            "fallback": "chat_excerpt",
        },
        "delivery_state_path": str(delivery_state_path) if delivery_state_path else None,
        "runner_command_template": build_runner_command_template(launcher_path, delivery_state_path),
        "chunk_size": chunk_size,
        "chunk_count": len(chunks),
        "markdown": markdown,
        "feishu_plan": feishu_plan,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--launcher-state", help="Optional launcher-state JSON path")
    parser.add_argument("--title", help="Task title override")
    parser.add_argument("--goal", help="Goal override")
    parser.add_argument("--summary", default="", help="Summary text used for the delivery wrapper")
    parser.add_argument("--markdown", help="Inline markdown / body text")
    parser.add_argument("--body-file", help="Path to markdown/text body file")
    parser.add_argument("--doc-title", help="Override Feishu doc title")
    parser.add_argument("--chunk-size", type=int, default=DEFAULT_CHUNK_SIZE)
    parser.add_argument("--write-json", help="Write result JSON to this path")
    args = parser.parse_args()

    launcher_state = {}
    if args.launcher_state:
        launcher_state = load_json(args.launcher_state)
    packet = launcher_state.get("handoff_packet") or {}
    body = args.markdown
    if args.body_file:
        body = Path(args.body_file).resolve().read_text(encoding="utf-8")

    result = build_delivery_contract(
        title=args.title or launcher_state.get("selected_title") or packet.get("title"),
        goal=args.goal or packet.get("goal"),
        summary=args.summary,
        body=body,
        launcher_state_path=args.launcher_state,
        doc_title=args.doc_title,
        chunk_size=args.chunk_size,
    )

    if args.write_json:
        save_json(args.write_json, result)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
