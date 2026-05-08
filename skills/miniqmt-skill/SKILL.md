---
description: MiniQMT / QMT / XtQuant 开发与实盘工程技能。覆盖环境搭建、证券代码规范、行情数据、下单撤单、账户持仓、策略框架、实盘运维与
  API 参数语义。用于处理 MiniQMT、QMT、XtQuant、xtdata、xttrader、迅投量化、QMT 实盘接入、策略迁移、行情下载、交易接口、账户查询、重连排障等任务。
metadata: {}
name: miniqmt-skill
---



# MiniQMT Skill

先按任务选读，不要一次性加载全部参考。


## 输出格式

返回结构化结果，包含：
- 执行状态（成功/失败）
- 关键数据（根据具体功能而定）
- 错误信息（如有）
- 下一步建议（可选）


## 默认工作流

1. 先读 `references/00-mece-map.md`，确定任务属于哪一类。
2. 再读对应主题文件：
   - 环境 / 安装 / 连接：`references/01-foundation-and-setup.md`
   - 标的 / 代码 / 市场后缀：`references/02-instruments-and-code-normalization.md`
   - 行情 / 历史 / 订阅 / L2 / 财务：`references/03-market-data-and-data-pipelines.md`
   - 下单 / 撤单 / 委托状态 / 成交：`references/04-trading-execution-and-order-lifecycle.md`
   - 账户 / 持仓 / 资产 / 风控：`references/05-account-state-positions-and-risk.md`
   - 策略框架 / 调度 / 日志 / 监控 / 回测迁移：`references/06-strategy-engineering-and-system-design.md`
   - 调试 / 重连 / 模拟盘 vs 实盘 / 生产化：`references/07-debugging-ops-and-production.md`
   - 参数速查 / 对象字段 / 返回结构 / 零散 FAQ：`references/08-api-semantics-and-object-model.md`
3. 做复杂实盘方案、架构设计、生产治理时，再补 `references/09-expert-playbook.md`。
4. 需要核对知识来源时，读：
   - 官方/半官方源入口：`references/10-official-source-map.md`
   - 社区/生态项目地图：`references/11-ecosystem-and-reuse-map.md`
   - 工程落地模式：`references/12-implementation-patterns.md`
5. 需要查官方 QMT Python API 文档目录时，按这个顺序读：
   - 自动抽取目录：`references/13-qmt-python-api-toc.md`
   - ContextInfo / 数据导航：`references/14-qmt-contextinfo-and-data-map.md`
   - 交易 / 回调导航：`references/15-qmt-trading-and-callback-map.md`
   - 对象 / 枚举 / 附录导航：`references/16-qmt-appendix-and-object-map.md`
6. 只有需要穷尽搜索全站知识时，才读 `references/99-full-faq.md`。

## 强制边界

- 把 **行情链路**、**交易链路**、**账户状态链路**、**策略调度链路** 分开分析，不要混成一个大类。
- 回答交易问题时，同时核对：
  - 标的代码是否规范
  - 账户类型是否匹配
  - 下单接口是同步还是异步
  - 成交/委托回报如何闭环
- 回答实盘工程问题时，同时核对：
  - 连接前置条件
  - 本地数据是否已补全
  - 回调是否过重
  - 模拟盘与实盘差异
  - 自动重连与失败恢复

## 刷新站点知识

站点 FAQ 已整理进 references。如需重新抓取并重建参考文件，运行：

```bash
python3 skills/miniqmt-skill/scripts/pull_miniqmt_help.py
```

运行后会更新 `references/00-mece-map.md`、8 个主题文件、专家手册和全量 FAQ。

## 验证脚本

```bash
python3 skills/miniqmt-skill/scripts/run_pull_smoke.py
```

## 输出要求

- 对用户先给结论，再给实现路径。
- 方案类输出至少包含：架构分层、关键接口、失效条件、验证步骤。
- 写代码时优先保持 **代码标准化、状态闭环、回调轻量、重连可恢复** 四个原则。


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.