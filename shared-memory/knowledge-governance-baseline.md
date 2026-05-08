# 6 代理共享知识治理基线（Governor × Wiki × brain）

状态：active
日期：2026-04-19

## 目标
把 tech-explorer-agent 已经跑通的 llmwiki 维护闭环，抽象成 6 个代理可共享的知识治理基线。

## 一、总体架构
- **Governor 主内**：系统使用、资源分配、技能调取、长任务推进、执行反省、技能进化
- **Wiki 主外**：外部知识、长期认知、概念/协议/决策/因果正文
- **brain 为底**：durable facts、shared world model、稳定共识

## 二、共享原则
1. 不追求 Governor 与 brain 的过度互传。
2. 轻连接、强协同。
3. 多代理默认 packet-first，不直写 canonical。
4. 高价值 Query 应可回流为 packet 候选。
5. 维护规则必须能被脚本检查，而不只停留在文档层。

## 三、最小共享执行口径
### 1. 写入顺序
- 先判断边界
- 先写 packet
- 再走 intake / merge / projection
- 再进入 canonical

### 2. 分层落点
- 系统治理 / 运行方法 / 运维排障 → Governor / System / Protocol
- 长期知识正文 → Wiki canonical
- 稳定共享事实 → brain
- 当前对话临时上下文 → session / memory

### 3. 自动触发规则
满足以下信号中的 2 条及以上，默认进入 packet 候选：
- 跨会话复用
- 概念 / 协议 / 决策 / 因果抽象
- 会改变后续系统维护或知识维护行为
- 多来源综合后的新结论
- 不只是回答，而是在产出规则 / 方法 / 框架

### 4. 最低治理能力
每个代理若要共享这套基线，至少应具备：
- 边界表
- runbook
- ingestion gate
- lint / review protocol
- query gate
- query candidate 入口

## 四、当前已在 tech-explorer-agent 验证通过的能力
- 页面类型 lint 已清零
- Query → packet → intake → archive / ledger 主链已通
- 高价值 Query 自动触发规则已有脚本实现
- runbook / index / protocol 已形成入口闭环

## 五、共享后的意义
这不是让 6 个代理共用一个 wiki 文案风格。
而是让 6 个代理共用同一套：
- 边界判断方式
- 入库准入规则
- 维护审计规则
- 回答回流方式

## 六、一句话口径
**6 代理共享的不是同一套话术，而是同一套知识治理方法。**
