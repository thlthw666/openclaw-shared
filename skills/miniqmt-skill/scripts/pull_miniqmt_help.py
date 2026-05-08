#!/usr/bin/env python3
"""Pull MINIQMT FAQ data from the site and generate MECE references for the skill."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, field
from html import unescape
from pathlib import Path
from typing import Iterable

import requests

DEFAULT_URL = "http://14.103.193.242:9999/miniqmt_help.html"
SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCES_DIR = SKILL_ROOT / "references"


@dataclass(frozen=True)
class Category:
    slug: str
    title: str
    scope: str
    include: str
    exclude: str
    patterns: tuple[str, ...] = field(default_factory=tuple)


CATEGORIES: tuple[Category, ...] = (
    Category(
        slug="01-foundation-and-setup",
        title="01 基础认知与环境搭建",
        scope="MINIQMT/QMT 是什么、核心模块、安装条件、Python/xtquant 兼容性、客户端与连接前置条件。",
        include="定义、安装、启动、依赖、session_id、客户端连接、入门自检。",
        exclude="具体行情下载、下单流程、持仓资产查询、策略框架设计。",
        patterns=(
            r"MINIQMT是什么",
            r"核心组件",
            r"架构设计理念",
            r"使用MINIQMT前",
            r"支持哪些Python版本",
            r"如何安装xtquant",
            r"如何安装第三方库",
            r"连接MiniQMT客户端失败",
            r"无法连接xtquant服务",
            r"Qt平台插件路径",
            r"xtquant.*更新",
            r"初次使用",
            r"Hello World",
            r"session_id",
            r"安装",
            r"启动",
            r"环境",
            r"依赖",
            r"客户端",
            r"登录",
            r"连接",
            r"路径",
            r"Python",
            r"xtquant库",
        ),
    ),
    Category(
        slug="02-instruments-and-code-normalization",
        title="02 标的体系与代码规范",
        scope="证券/合约/市场代码、股票/债券/基金/期货/期权等品种识别与规范化。",
        include="证券类型判断、交易品种边界、沪深北代码规范、市场后缀处理、可融资融券标的识别。",
        exclude="历史行情获取、委托参数、账户资金、策略调度。",
        patterns=(
            r"证券代码",
            r"股票代码",
            r"规范化.*代码",
            r"北交所",
            r"上交所",
            r"深交所",
            r"沪市",
            r"深市",
            r"证券类型",
            r"交易品种",
            r"合约",
            r"标的",
            r"债券",
            r"基金",
            r"可融资融券标的",
            r"证券市场",
            r"代码格式",
            r"市场代码",
        ),
    ),
    Category(
        slug="03-market-data-and-data-pipelines",
        title="03 行情数据与数据管线",
        scope="xtdata、实时/历史行情、K线/Tick/L2、订阅、下载、复权、财务与板块数据。",
        include="行情读取、download_history_data、get_market_data、订阅、字段结构、本地数据落盘。",
        exclude="下单撤单、账户资产持仓、策略状态机、生产运维。",
        patterns=(
            r"xtdata",
            r"行情",
            r"K线",
            r"分笔",
            r"分时",
            r"Tick",
            r"tick",
            r"L2",
            r"历史数据",
            r"实时数据",
            r"订阅",
            r"quote",
            r"whole_quote",
            r"get_market_data",
            r"download_history_data",
            r"financial",
            r"财务",
            r"板块",
            r"除权",
            r"复权",
            r"行情数据",
            r"数据下载",
            r"本地数据存储",
        ),
    ),
    Category(
        slug="04-trading-execution-and-order-lifecycle",
        title="04 交易执行与订单生命周期",
        scope="xttrader 下单/撤单/改单、同步异步接口、委托状态、成交回报、各类交易场景。",
        include="order_stock 参数、价格类型、委托状态、撤单、同步/异步、信用/期货/期权/ETF 交易动作。",
        exclude="静态行情下载、纯账户查询、策略架构、生产故障排查。",
        patterns=(
            r"下单",
            r"委托",
            r"撤单",
            r"买入",
            r"卖出",
            r"order_",
            r"order type",
            r"order_type",
            r"同步接口",
            r"异步接口",
            r"报单",
            r"成交回报",
            r"委托回报",
            r"订单状态",
            r"撤销",
            r"成交",
            r"信用交易",
            r"期货交易",
            r"期权交易",
            r"融券",
            r"融资",
            r"市价单",
            r"限价单",
        ),
    ),
    Category(
        slug="05-account-state-positions-and-risk",
        title="05 账户状态、持仓与风控",
        scope="账户类型、资产/可用资金/冻结资金、持仓对象、账户状态、仓位与风控查询。",
        include="query_stock_positions、query_stock_asset、账户状态、资金和持仓对象字段、风控视图。",
        exclude="行情读取、下单参数、策略调度、异常恢复。",
        patterns=(
            r"账户",
            r"账号",
            r"持仓",
            r"资产",
            r"可用资金",
            r"总资产",
            r"冻结",
            r"可用",
            r"盈亏",
            r"保证金",
            r"风险",
            r"回撤",
            r"仓位",
            r"query_stock_positions",
            r"query_stock_asset",
            r"账户状态",
        ),
    ),
    Category(
        slug="06-strategy-engineering-and-system-design",
        title="06 策略工程与系统设计",
        scope="策略框架、调度、状态管理、日志监控、因子/选股、回测迁移与实盘工程化。",
        include="策略骨架、Backtrader 迁移、轮询/调度、状态机、日志、监控、绩效、选股因子。",
        exclude="安装连接、单纯行情 API 细节、单笔下单参数、基础排障。",
        patterns=(
            r"策略",
            r"框架",
            r"Backtrader",
            r"轮询",
            r"定时",
            r"状态管理",
            r"日志",
            r"监控",
            r"因子",
            r"选股",
            r"多线程",
            r"模块",
            r"调度",
            r"性能优化",
            r"绩效",
            r"组合",
            r"信号",
            r"自动交易",
            r"实盘框架",
        ),
    ),
    Category(
        slug="07-debugging-ops-and-production",
        title="07 调试排障、运维与生产化",
        scope="错误排查、自动重连、模拟盘/实盘差异、部署、流控、性能与生产运行边界。",
        include="异常/错误/失败、自动重连、部署、实盘上线检查、流控、清理过期数据、未来函数风险。",
        exclude="单纯 API 参数释义、正常行情读取和委托参数说明。",
        patterns=(
            r"报错",
            r"错误",
            r"异常",
            r"调试",
            r"排查",
            r"自动重连",
            r"重连",
            r"实盘",
            r"模拟盘",
            r"生产",
            r"部署",
            r"兼容",
            r"卡住",
            r"超时",
            r"线程安全",
            r"内存",
            r"崩溃",
            r"失败",
            r"原因有哪些",
            r"数据下载很慢",
            r"性能瓶颈",
            r"流量控制",
            r"未来函数",
        ),
    ),
    Category(
        slug="08-api-semantics-and-object-model",
        title="08 API 语义、参数与对象模型",
        scope="返回结构、对象字段、参数格式、回调约束、通用问答与零散语义说明。",
        include="参数格式/可选值、对象字段、返回值、时间格式、period、回调语义、杂项 FAQ。",
        exclude="前面七类已能明确归属的主题性知识。",
        patterns=(
            r"返回.*结构",
            r"返回的数据结构",
            r"返回值",
            r"包含哪些信息",
            r"参数有哪些",
            r"参数是什么",
            r"格式是什么",
            r"可选值",
            r"对象",
            r"属性",
            r"字段",
            r"如何区分",
            r"什么意思",
            r"作用是什么",
            r"period",
            r"start_time",
            r"end_time",
            r"回调函数",
            r"推荐的量化学习库",
            r"学习代码时需要注意",
        ),
    ),
)


def fetch_html(url: str) -> str:
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    response.encoding = response.encoding or "utf-8"
    return response.text


def extract_title(html: str) -> str:
    match = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
    if not match:
        return "MINIQMT FAQ"
    return unescape(match.group(1)).strip()


def extract_qa_data(html: str) -> list[dict]:
    match = re.search(r"const\s+qaData\s*=\s*(\[.*?\])\s*;", html, re.S)
    if not match:
        raise ValueError("Unable to locate qaData JSON array in HTML")
    return json.loads(match.group(1))


def classify_question(question: str) -> Category:
    for category in CATEGORIES:
        if any(re.search(pattern, question, re.I) for pattern in category.patterns):
            return category
    return CATEGORIES[-1]


def bucketize(items: Iterable[dict]) -> dict[str, list[dict]]:
    buckets: dict[str, list[dict]] = {category.slug: [] for category in CATEGORIES}
    for item in items:
        category = classify_question(item["question"])
        buckets[category.slug].append(item)
    return buckets


def render_header(title: str, source_url: str, count: int) -> str:
    return (
        f"# {title}\n\n"
        f"> 来源：`{source_url}`\n"
        f"> 抽取时间：由 `scripts/pull_miniqmt_help.py` 生成\n"
        f"> 问答总数：**{count}**\n\n"
    )


def render_mece_map(title: str, source_url: str, qa_items: list[dict], buckets: dict[str, list[dict]]) -> str:
    lines = [render_header(f"{title} · MECE导航图", source_url, len(qa_items))]
    lines.append("## 使用原则\n")
    lines.append("- 先按任务类型选类，再读对应参考文件；不要一口气把 500 条 FAQ 全塞进上下文。")
    lines.append("- 主题知识优先读 01-07；只有参数释义、对象字段、回调语义等零散问题，再读 08。")
    lines.append("- 需要覆盖全部站点知识时，再读 `99-full-faq.md`。\n")
    lines.append("## 分类边界\n")
    for category in CATEGORIES:
        count = len(buckets[category.slug])
        lines.append(f"### {category.title}（{count} 条）")
        lines.append(f"- **范围**：{category.scope}")
        lines.append(f"- **包含**：{category.include}")
        lines.append(f"- **不含**：{category.exclude}")
        lines.append(f"- **文件**：`references/{category.slug}.md`\n")
    lines.append("## 专家化阅读顺序\n")
    lines.append("1. 先读 `01-foundation-and-setup.md` 建立心智模型。")
    lines.append("2. 行情侧问题读 `03-market-data-and-data-pipelines.md`。")
    lines.append("3. 交易侧问题读 `04-trading-execution-and-order-lifecycle.md` + `05-account-state-positions-and-risk.md`。")
    lines.append("4. 做实盘/框架/迁移时读 `06-strategy-engineering-and-system-design.md` + `07-debugging-ops-and-production.md`。")
    lines.append("5. 卡在对象字段、时间格式、参数含义时，再补 `08-api-semantics-and-object-model.md`。\n")
    return "\n".join(lines) + "\n"


def get_answer_text(item: dict) -> str:
    raw = item.get("answer") or item.get("knowledge_base") or item.get("content") or ""
    return str(raw).strip().replace("\r\n", "\n")


def render_category_doc(category: Category, source_url: str, items: list[dict], total_count: int) -> str:
    lines = [render_header(category.title, source_url, total_count)]
    lines.append(f"## 分类说明\n- **范围**：{category.scope}\n- **包含**：{category.include}\n- **不含**：{category.exclude}\n")
    lines.append("## 问答\n")
    for item in items:
        q = item["question"].strip()
        a = get_answer_text(item)
        lines.append(f"### {item['id']}. {q}\n")
        lines.append(f"{a}\n")
    return "\n".join(lines) + "\n"


def render_full_faq(title: str, source_url: str, items: list[dict]) -> str:
    lines = [render_header(f"{title} · 全量FAQ", source_url, len(items))]
    lines.append("## 说明\n")
    lines.append("- 本文件保留站点内嵌 `qaData` 的全量问答，按原始 id 顺序展开。")
    lines.append("- 平时优先读取分主题文件；只有需要穷尽搜索时再读本文件。\n")
    lines.append("## 全量问答\n")
    for item in items:
        lines.append(f"### {item['id']}. {item['question'].strip()}\n")
        lines.append(f"{get_answer_text(item)}\n")
    return "\n".join(lines) + "\n"


def render_playbook(source_url: str, total_count: int) -> str:
    return f'''# 09 专家级实盘工程手册

> 来源融合：`{source_url}` 的 {total_count} 条 FAQ + 本地既有 QMT 实盘工程经验

## 一句话心智模型

MINIQMT 不是“云端量化平台”，而是 **本地 Python 策略进程 + 本地 MiniQMT/QMT 客户端 + xtquant 接口层** 的三段式架构。真正稳定的系统，核心不是把 API 背熟，而是把 **数据、交易、状态、重连、风控** 五条链路拆开治理。

## MECE 专家框架

### 1. 环境层
- 确认券商支持 MiniQMT/QMT 模式。
- 确认 Python 与 xtquant 版本兼容。
- 先打通最小连接，再上策略，不要直接从复杂框架起手。

### 2. 数据层
- 历史数据与实时订阅是两套节奏：先补历史，再接实时。
- 本地落盘、字段结构、复权方式要在策略入口统一，不要在信号层临时拼。
- 证券代码统一成带市场后缀的标准格式，避免跨模块混乱。

### 3. 交易层
- 下单动作、订单状态、成交回报必须用同一套主键贯穿日志与状态机。
- 同步/异步接口不要混着写；一个策略要先选主执行模型。
- 模拟盘能过，不等于实盘能跑；市价单、流控、成交反馈时序都可能不同。

### 4. 状态层
- 账户、持仓、可用资金、冻结资金要作为独立状态快照管理。
- 不要在多个线程/回调里随意改共享状态；先入队，再在主循环里归并。
- 回调里少做重活，尤其少做阻塞查询和复杂 I/O。

### 5. 生产层
- 自动重连、重复推送去重、日志回放、失败恢复是实盘系统刚需，不是锦上添花。
- 实盘前至少做：最小连接测试、历史数据完整性测试、仿真下单测试、异常回放测试。
- 高频轮询前先确认是否能用订阅替代；订阅优先，轮询兜底。

## 默认实战建议

### 做行情研究时
1. 先统一代码格式。
2. 先补历史数据。
3. 再订阅实时行情。
4. 最后在策略层做指标/因子计算。

### 做实盘交易时
1. 先最小化下单流程（下单 → 查单 → 成交回报 → 持仓变化）。
2. 再增加风控、限频、撤单重试。
3. 最后再把策略信号接进去。

### 做框架迁移时
- Backtrader/研究框架迁 MiniQMT，不要直接搬执行层；先抽象出：
  - 数据适配器
  - 信号层
  - 状态层
  - 执行层
  - 风控层

## 常见误区
- 把 MiniQMT 当成“只要能连上就能稳定实盘”的简单接口。
- 把行情、账户、下单状态混在同一个类里硬写。
- 在回调里做重查询、重计算、重写盘。
- 不做代码标准化和订单主键管理，导致后续对账困难。
- 用模拟盘结论直接替代实盘验证。

## 推荐阅读路径
- 入门：`01-foundation-and-setup.md`
- 行情：`03-market-data-and-data-pipelines.md`
- 交易：`04-trading-execution-and-order-lifecycle.md`
- 账户/风控：`05-account-state-positions-and-risk.md`
- 工程化：`06-strategy-engineering-and-system-design.md`
- 生产问题：`07-debugging-ops-and-production.md`
- 参数速查：`08-api-semantics-and-object-model.md`
'''


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pull MINIQMT FAQ and generate skill references")
    parser.add_argument("--url", default=DEFAULT_URL, help="FAQ page URL")
    parser.add_argument("--references-dir", default=str(REFERENCES_DIR), help="Where to write markdown references")
    args = parser.parse_args()

    references_dir = Path(args.references_dir).resolve()
    html = fetch_html(args.url)
    title = extract_title(html)
    qa_items = extract_qa_data(html)
    buckets = bucketize(qa_items)

    write_text(references_dir / "00-mece-map.md", render_mece_map(title, args.url, qa_items, buckets))
    for category in CATEGORIES:
        write_text(
            references_dir / f"{category.slug}.md",
            render_category_doc(category, args.url, buckets[category.slug], len(qa_items)),
        )
    write_text(references_dir / "09-expert-playbook.md", render_playbook(args.url, len(qa_items)))
    write_text(references_dir / "99-full-faq.md", render_full_faq(title, args.url, qa_items))

    summary = {category.slug: len(buckets[category.slug]) for category in CATEGORIES}
    print(json.dumps({"title": title, "total": len(qa_items), "categories": summary}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
