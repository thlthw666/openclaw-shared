---
description: '统一任务状态 Ledger 写入技能：长任务状态跳变时强制追加到账本，维持跨会话状态一致。


  触发场景：用户明确请求此功能时


  关键词：task、ledger、update'
metadata: {}
name: task-ledger-update
---



# Task-Ledger-Update Skill


## 输出格式

返回结构化结果，包含：
- 执行状态（成功/失败）
- 关键数据（根据具体功能而定）
- 错误信息（如有）
- 下一步建议（可选）


## Description
统一任务状态 Ledger 写入技能。任何长任务进入 running 或发生状态跳变时，强制向单一 Ledger 文件追加记录，确保跨会话和子代理间的状态一致性。

## Trigger Conditions
- 长任务进入 `running` 状态
- 任务发生里程碑跳变（accepted → running → completed / failed）
- 子代理完成执行并回传结果
- 主代理做验收判定（Pass / Revise / Fail）

## Ledger File
- 路径：`/root/.openclaw/workspace-general-agent/task-ledger.md`
- 格式：追加写入，不覆盖

## Execution Steps

### Step 1: 读取当前 Ledger（可选，用于去重）
```bash
tail -20 /root/.openclaw/workspace-general-agent/task-ledger.md 2>/dev/null
```

### Step 2: 追加状态记录
每次状态跳变时，追加以下格式的记录：

```markdown
## [TASK-ID] YYYY-MM-DD HH:MM
- **任务名**: <task_name>
- **状态**: accepted | running | completed | failed
- **里程碑**: <milestone_description>
- **执行者**: <agent_id>
- **证据**: <link_or_file_path>
- **下一步**: <next_action>
```

### Step 3: 通知主代理（如从子代理触发）
如果从子代理触发，回传结构：
```
Status: success | partial | failed
Result: 已写入 Ledger，条目 ID: <TASK-ID>
Evidence: task-ledger.md#<TASK-ID>
Risks: 无
Next: 主代理验收
```

## Rules
1. **单一真理源**：所有代理的任务状态以 `task-ledger.md` 为准，不以会话记忆为准
2. **强制写入**：任何状态跳变必须写入，不能只更新会话变量
3. **心跳复读**：子代理心跳更新时，必须先读 Ledger 再更新自身状态
4. **去重原则**：同一任务同一状态不重复写入（检查最近 20 行）

## Integration
- 与 `long-task-skill` 配合使用
- 与 `orchestration-frontdoor` 配合使用
- 子代理回传时自动触发本技能

## Example
```bash
# 写入示例
cat >> /root/.openclaw/workspace-general-agent/task-ledger.md << 'EOF'

## [深度研究-001] 2026-03-24 21:30
- **任务名**: 缠论背驰研究
- **状态**: completed
- **里程碑**: 飞书文档已交付
- **执行者**: general-agent
- **证据**: https://www.feishu.cn/wiki/xxx
- **下一步**: 主代理验收
EOF
```


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.