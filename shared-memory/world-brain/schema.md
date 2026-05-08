# World Brain Schema

## 通用页面骨架

```markdown
---
type: person | org | project | concept | article | daily | source
slug: stable-id
title: 页面标题
status: active | watch | paused | archived
updated: YYYY-MM-DD
source_of_truth: world-brain
confidence: high | medium | low
tags: []
aliases: []
---

## Executive Summary
一句到一段，30 秒内说明“这是什么 / 为什么重要”。

## Compiled Truth
当前最佳理解。这里可以重写，不要做流水追加。

## State
结构化关键信息：角色、阶段、关系、范围、状态、优先级等。

## Open Threads
当前未解决问题、待验证点、待跟进项。解决后移出本区，并在 Timeline 留痕。

## See Also
相关页面链接。

---

## Timeline
- YYYY-MM-DD | 来源 | 发生了什么 / 修正了什么
- YYYY-MM-DD | 来源 | 新证据、反例、结论变化
```

## 核心规则

### 1. Above the line = 重写层
分隔线 `---` 以上是当前最佳理解：
- 可以重写
- 应随着新证据更新
- 目标是让人 30 秒读懂现状

### 2. Below the line = 追加层
分隔线以下的 `Timeline`：
- 只追加，不修改历史条目
- 若过去结论错了，用新条目修正，不回改旧记录
- 每条都尽量带来源

### 3. 结论必须能回溯到证据
- `Compiled Truth` 里的关键判断，必须能在 `Timeline` 里找到支撑
- 没有证据的强判断，要标 `confidence: low` 或明确写成推测

### 4. Open Threads 只放未解决问题
- 已解决的问题移出 `Open Threads`
- 在 `Timeline` 增加“已解决/已证伪/已收口”的条目

### 5. Cross-link 不复制正文
- 其他页面只写一句摘要，然后链接回主家
- 不要在多个页面各自维护一份“当前事实”

## 各类型页面补充要求

### people/
最少包含：
- 身份 / 角色
- 与我们的关系
- 当前关注点
- 关键事件时间线

### orgs/
最少包含：
- 组织性质
- 当前状态
- 关键人物
- 与相关项目/文章的链接

### projects/
最少包含：
- 目标
- 当前阶段
- 负责人 / 所属方
- 下一步
- 关键里程碑时间线

### concepts/
最少包含：
- 一句话定义
- 什么时候用
- 什么时候不用
- 相关反例 / 失效条件

### articles/
最少包含：
- 原始链接
- 核心主张
- 真正值得借鉴的部分
- 不值得照抄的部分
- 与当前体系的映射

## 来源格式建议
Timeline 建议统一写成：
- `YYYY-MM-DD | Source: <来源> | <事件/判断>`

来源可以是：
- 用户直接说明
- 微信文章
- GitHub README / 源码
- 官方文档
- 会议记录
- 研究报告

## 升级规则
以下内容可以从普通笔记晋升为 world-brain 页面：
- 重复被引用两次以上
- 跨任务复用明显
- 会影响后续判断
- 已有结构化结论，不再只是原始材料

## 降级/归档规则
以下内容不应长期停留在主目录：
- 已失效且无追踪价值
- 纯过程噪音
- 一次性抓取残片
- 可被更高质量页面完全吸收的重复页
