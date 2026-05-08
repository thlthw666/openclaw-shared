#!/usr/bin/env python3
"""Extract the QMT Python API doc table of contents into a markdown reference."""

from __future__ import annotations

import argparse
import re
from collections import defaultdict
from pathlib import Path

import requests
from bs4 import BeautifulSoup

DEFAULT_URL = "https://qmt.ptradeapi.com/QMT_Python_API_Doc.html"
SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCES_DIR = SKILL_ROOT / "references"

SECTION_RULES = [
    ("01-策略生命周期与运行机制", lambda href, text: text.startswith("1.") or text.startswith("2.") or "init()" in text or "handlebar()" in text),
    ("02-ContextInfo 对象", lambda href, text: "ContextInfo" in text and "获取数据" not in text and "交易函数" not in text and "绘图函数" not in text),
    ("03-数据接口", lambda href, text: "获取数据" in text or re.search(r"get_|subscribe_|unsubscribe_|财务|因子|ETF|期权|交易日|龙虎榜|换手率", text)),
    ("04-交易函数", lambda href, text: "交易函数" in text or re.search(r"passorder|order_|buy_|sell_|cancel|get_trade_detail_data|get_last_order_id|两融|新股申购", text, re.I)),
    ("05-实时回调", lambda href, text: "callback" in text.lower() or "主推" in text),
    ("06-引用与绘图", lambda href, text: "引用函数" in text or "绘图函数" in text or re.search(r"ext_data|paint\(|draw_", text)),
    ("07-财务与多因子", lambda href, text: text.startswith("4.") or text.startswith("5.") or "财务" in text or "多因子" in text or "ASHARE" in text or "PERSHARE" in text),
    ("08-附录与对象/枚举", lambda href, text: text.startswith("6.") or "附录" in text or re.search(r"account |order |deal |position |enum_", text)),
]


def fetch_html(url: str) -> str:
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    resp.encoding = resp.apparent_encoding or resp.encoding or "utf-8"
    return resp.text


def extract_toc(html: str) -> list[tuple[str, str]]:
    soup = BeautifulSoup(html, "html.parser")
    items: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        text = " ".join(a.get_text(" ", strip=True).split())
        if not href.startswith("#") or not text:
            continue
        key = (href, text)
        if key in seen:
            continue
        seen.add(key)
        items.append(key)
    return items


def classify(href: str, text: str) -> str:
    for name, rule in SECTION_RULES:
        if rule(href, text):
            return name
    return "09-其他目录"


def render_markdown(url: str, items: list[tuple[str, str]]) -> str:
    buckets: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for href, text in items:
        buckets[classify(href, text)].append((href, text))

    lines = [
        "# 13 QMT Python API 文档目录索引",
        "",
        f"> 来源：`{url}`",
        "> 由 `scripts/pull_qmt_api_toc.py` 自动抽取站内目录锚点生成",
        f"> 目录项总数：**{len(items)}**",
        "",
        "## 使用方法",
        "",
        "- 先看本文件，确定要跳去的官方文档章节。",
        "- 再结合 `14-qmt-contextinfo-and-data-map.md`、`15-qmt-trading-and-callback-map.md`、`16-qmt-appendix-and-object-map.md` 做人工理解。",
        "- 本文件偏机器索引，不替代人工解释层。",
        "",
    ]
    for section in [name for name, _ in SECTION_RULES] + ["09-其他目录"]:
        entries = buckets.get(section, [])
        if not entries:
            continue
        lines.append(f"## {section}（{len(entries)}）")
        lines.append("")
        for href, text in entries:
            lines.append(f"- `{href}` {text}")
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Pull QMT Python API TOC")
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument("--output", default=str(REFERENCES_DIR / "13-qmt-python-api-toc.md"))
    args = parser.parse_args()

    html = fetch_html(args.url)
    items = extract_toc(html)
    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_markdown(args.url, items), encoding="utf-8")
    print(f"wrote {output} ({len(items)} items)")


if __name__ == "__main__":
    main()
