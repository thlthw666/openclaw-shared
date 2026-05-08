---
title: feishu-bitable-snapshot
category: feishu
tags: [feishu, bitable, snapshot, shared]
lifecycle: P0
modified: 2026-03-29
source: writer-agent
---

# 飞书多维表格结构快照（Bitable Snapshot）

灵感来源：[feishu-bitable-ai-assistant](https://github.com/selvaluo/feishu-bitable-ai-assistant) 的「一键同步表结构」能力。

**核心价值**：在做任何分析、优化、写入操作前，先一次性拉取完整表结构上下文，让 AI 真正理解这张表在干什么。

---

## 何时使用

- 用户说「帮我看看这张表」「分析表结构」「优化字段设计」
- 需要向 AI 解释一张陌生多维表格的全貌
- 准备执行复杂写入/迁移任务前，先建立完整上下文
- 需要理解多张表之间的关联关系

---

## 标准快照流程（三步）

### Step 1：拉取所有数据表

```
feishu_bitable_app_table.list(app_token)
```

返回所有 table_id + table_name，建立表名索引。

### Step 2：逐表拉取字段定义

```
feishu_bitable_app_table_field.list(app_token, table_id)
```

对每张表执行，获取：
- field_id、field_name
- type（字段类型编号）
- ui_type（前端显示类型）
- property（关联表 id、单选选项列表等）

### Step 3：（可选）拉取视图列表

```
feishu_bitable_app_table_view.list(app_token, table_id)
```

了解每张表有哪些视图（表格视图、看板、甘特等）。

---

## 快照输出格式（标准结构化摘要）

完成后，输出如下格式的结构化摘要，作为后续 AI 分析的上下文：

```
📊 多维表格结构快照
App: <app_token>
共 N 张数据表

### 表1：<table_name>（<table_id>）
字段列表：
- <field_name>（<ui_type>）[主字段]
- <field_name>（<ui_type>）
- <field_name>（关联表：<table_name>）
...

### 表2：<table_name>（<table_id>）
...

表间关联关系：
- 表A.<字段名> → 关联 → 表B
- 表C.<字段名> → 关联 → 表A
```

---

## 字段类型速查（type 编号）

| type | 名称 | ui_type 常见值 |
|------|------|----------------|
| 1 | 文本 | Text |
| 2 | 数字 | Number |
| 3 | 单选 | SingleSelect |
| 4 | 多选 | MultiSelect |
| 5 | 日期 | DateTime |
| 7 | 复选框 | Checkbox |
| 11 | 人员 | User |
| 13 | 电话 | Phone |
| 15 | 超链接 | Url |
| 17 | 附件 | Attachment |
| 18 | 关联 | Link |
| 19 | 查找引用 | Lookup |
| 20 | 公式 | Formula |
| 21 | 双向关联 | DuplexLink |
| 22 | 地理位置 | Location |
| 23 | 群组 | GroupChat |
| 1001 | 创建时间 | CreatedTime |
| 1002 | 最后更新时间 | ModifiedTime |
| 1003 | 创建人 | CreatedUser |
| 1004 | 修改人 | ModifiedUser |
| 1005 | 自动编号 | AutoNumber |

---

## 分析维度（快照完成后可做的事）

1. **字段合理性分析**：是否有重复字段、命名不清晰的字段、类型选错的字段
2. **关联关系梳理**：多张表之间的关联是否清晰，有无循环依赖
3. **视图覆盖分析**：是否有表缺少常用视图（如甘特、看板）
4. **写入前校验**：确认目标字段的 type/ui_type，避免格式错误
5. **优化建议**：参照 feishu-bitable-ai-assistant 的思路，给出搭建优化建议

---

## 注意事项

- 字段数上限 300/表，视图数上限 200/表，快照时无需全量拉取可分页
- 关联字段（type=18/21）的 property 中含有 `linked_table_id`，是跨表分析的关键
- 公式字段（type=20）和查找引用（type=19）是**只读**的，不能写入
- 快照结果可写入 SESSION-STATE.md 作为当前任务的工作记忆
