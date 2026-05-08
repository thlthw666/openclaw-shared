---
title: 演化规则（Evolution Rules）
description: 六代理核心规则，包含铁律、自动化机制、执行检查点
tags: [rules, evolution, core, agent]
agent: [all]
---

# 演化规则（Evolution Rules）

> 规则是给机器执行的，不是给人读的。
> 人只需要记住3条，机器自动执行其余的。

## 铁律（只有4条，违反就记录）

### 1. 微信文章 → 技能链
→ 详见 [[wechat-reader-rules|微信文章读取规则]]

### 2. 资产优先级
→ 详见 [[asset-priority-rules|资产优先级规则]]

### 3. 违反立即记录
触发：被用户纠正 / 发现错误 / 找到更好路径
动作：写入 Growth-Log.md

### 4. 基础设施思维
→ 技能是基础设施，不是临时工具
→ 维护 > 替换，持久化 > 重试，记录 > 遗忘

## 自动化机制

| 文件 | 作用 |
|------|------|
| rule_enforcer.py | 执行检查 |
| metrics.py | 追踪遵循率 |
| error-patterns.md | 错误记录 |

## 验证方法

```bash
python3 /root/.openclaw/shared-memory/rule-enforcement/rule_enforcer.py check "<任务>"
```

## Skill Graph 导航

- 入口：[[INDEX|Skill Graph 索引]]
- 规则：[[wechat-reader-rules|微信规则]] | [[asset-priority-rules|资产规则]]
- 技能：[[skill-governor|skill-governor]]
- 记忆：[[memory-system|记忆系统]]

---

*最后更新：2026-04-30*
