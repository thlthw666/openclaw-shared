---
description: Use when the user sends an article link and asks to 萃取、提炼、抽卡、入库或写入飞书多维表格.
  Especially for article-to-knowledge workflows that must preserve evidence, logic,
  cases, actions, and boundaries instead of flattening everything into one summary.
metadata: {}
name: article-card-to-bitable
---



# Article Card To Bitable


## 输出格式

### 执行前准备

在执行核心功能前，先读取必要的上下文：
1. 检查相关配置文件
2. 读取用户偏好设置
3. 确认依赖项可用性



返回结构化结果，包含：
- 执行状态（成功/失败）
- 关键数据（根据具体功能而定）
- 错误信息（如有）
- 下一步建议（可选）


## Overview

把文章链接变成“可入知识系统”的结构化对象，不再只产 1 句摘要。

v2 目标：把 skill 从**摘要器**升级成**知识折叠器**。
默认流程是：

`正文 → 信息分型 → 六个不变量 → 卡型皮肤 → 主表 + 扩展层入库`

## 何时直接命中

如果用户消息同时满足下面两项，直接用本技能：

- 出现文章链接（尤其 `http(s)://`、`mp.weixin.qq.com`）
- 同时出现“萃取 / 提炼 / 抽卡 / 入表 / 入多维表格 / 入库 / 写入多维表格 / 知识卡 / 知识晶体”之一

不要先走泛化网页总结流程。

## 固定目标

读：`references/target-bitable.md`

当前 v2 主路径：
- App：`MUo2b8dUraIN41szXhQcMPtznFd`
- 主表：`信息主表`（`tblc4fwXuEssRPnQ`）
- 扩展层：`证据表 / 案例表 / 逻辑表 / 行动表 / 边界表`

兼容回退：
- `知识晶体库 (本体涌现版)`（`tblTMDBubZT55uiq / vewCIkf2SP`）

## 自动路由入口（writer-agent）

运行时入口：`scripts/automate_extraction.py`

推荐用法：

```bash
python3 scripts/automate_extraction.py match --message "把这篇文章萃取后入库 https://mp.weixin.qq.com/..."
python3 scripts/automate_extraction.py plan --message "把这篇文章抽卡后写入多维表格 https://example.com/post"
python3 scripts/automate_extraction.py run --message "把这篇文章萃取后入库 https://mp.weixin.qq.com/..."
```

路由规则：
- **微信文章**：`run` 可直接自动调用 `wechat-reader` 抓正文，再串到 `extract_cards.py`
- **非微信文章**：先用 `web_fetch` 抓正文，再传 `--article-md-path` 给 `run`
- **只做判定**：优先调用 `match`
- **只看下一步怎么跑**：优先调用 `plan`

技能目录内也提供薄包装入口，便于从技能上下文直接调用：

```bash
python3 skills/article-card-to-bitable/scripts/automate_extraction.py plan --message "把这篇文章萃取后入库 https://mp.weixin.qq.com/..."
```

## Workflow

### 1) 抓正文

先判断链接类型：

- **微信公众号**：优先直接走自动路由入口
  - 命令：`python3 scripts/automate_extraction.py run --message "把这篇文章萃取后入库 <URL>"`
  - 底层会自动调用：`node ~/.openclaw/skills/wechat-reader/main.js json "<URL>"`
- **其他文章链接**：优先 `web_fetch`；必须渲染时再用 browser
  - 抓到正文后再调用：`python3 scripts/automate_extraction.py run --url "<URL>" --article-md-path /path/to/article.md`

保留以下元信息：
- `article_title`
- `article_url`
- `published_time`
- `article_markdown`

### 2) 生成结构化知识折叠结果

提示词模板：`references/knowledge-crystal-prompt.md`

默认要求：
- 输出 **1 个 JSON 对象**，不是 markdown 卡片
- 必须保留 6 个不变量：
  - 核心判断
  - 关键证据
  - 逻辑链
  - 案例锚点
  - 行动启示
  - 边界条件
- 必须输出：
  - `info_type`
  - `card_type`
  - `three_level_tags`
  - `invariants`
  - `fold_layers`
  - `knowledge_links`

脚本调用：

```bash
python3 scripts/extract_cards.py extract \
  --input article.md \
  --prompt-file references/knowledge-crystal-prompt.md \
  --article-title "..." \
  --article-url "..." \
  --published-time "..." \
  --output result.json
```

现在默认后端是：
- `auto`：优先使用完整的 `OPENAI_API_KEY + OPENAI_MODEL`
- 若未提供完整 OpenAI 环境，则自动回退到 `openclaw agent`
- 回退默认 agent：`writer-agent`

也可显式指定：

```bash
python3 scripts/extract_cards.py extract \
  --backend openclaw-agent \
  --openclaw-agent writer-agent \
  --input article.md \
  --prompt-file references/knowledge-crystal-prompt.md \
  --output result.json
```

### 3) 归一化为 Bitable payload

```bash
python3 scripts/extract_cards.py parse-card \
  --card-file result.json \
  --article-title "标题" \
  --article-url "https://..." \
  --published-time "2026-03-14" \
  --output record.json
```

脚本会同时输出：

- `bitable_main_fields` → `信息主表`
- `bitable_extension_records.evidence` → `证据表`
- `bitable_extension_records.cases` → `案例表`
- `bitable_extension_records.logic` → `逻辑表`
- `bitable_extension_records.actions` → `行动表`
- `bitable_extension_records.boundaries` → `边界表`
- `bitable_card_fields` → `知识晶体库` 单表兼容写法
- `bitable_legacy_fields` → 旧 `数据表` 保底兼容

### 4) 写入 Feishu Bitable

优先写 v2 主路径：

1. `feishu_bitable_app_table_record.create` 写 `信息主表`
2. `feishu_bitable_app_table_record.batch_create` 分别写扩展层 5 张表

如果扩展层失败、权限不足、或用户明确要求单表模式：

3. 回退写 `知识晶体库 (本体涌现版)` 的 `bitable_card_fields`

再不行才回退旧 `数据表`。

### 5) 回复用户

只回 1 句话：

- 成功：已完成抓取、折叠、入库
- 失败：明确卡在抓取 / 模型输出 / 解析 / 授权 / 写表哪一步

## 解析原则

### 六个不变量 > 卡型皮肤

卡型只是前台皮肤，不能决定删掉哪些信息。

### 主表只放骨架

`信息主表` 只放：标题、来源、核心结论、关键信息点、可执行动作、标签、状态。

### 证据/案例/逻辑/行动/边界进扩展层

不要再把这些都塞进一个摘要字段。

## Notes

- 单篇文章默认只处理 1 个结构化对象
- 如果原文缺少某个不变量，保留空数组，不编造
- `three_level_tags` 固定格式：`一级/二级/三级`
- `知识网链接` 缺失可以留空，但不能编造
- 缺发布日期时，用抓取当天北京时间零点时间戳


## Out of Scope

本技能**不适用**于以下场景：
- 需要实时交互或人工判断的复杂决策
- 超出技能明确定义范围的任务
- 需要其他专用技能或工具的场景

遇到不适用场景时，应主动告知用户并推荐合适的替代方案。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.