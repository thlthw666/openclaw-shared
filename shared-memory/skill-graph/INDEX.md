# Skill Graph 索引

> 本索引是注意力入口点。Agent 读取它，理解全局，然后顺着与当前对话相关的链接走。

## 🎯 快速导航

### 执行规则
- [[wechat-reader-rules|微信文章读取]] → 读取微信文章的完整规则链
- [[asset-priority-rules|资产优先级]] → Skill > API > 脚本 > 浏览器
- [[delivery-defense-rules|投递防御]] → 三层投递防御机制

### 技能
- [[skill-governor|skill-governor]] → 任务分解、成本优化、运行时监控
- [[tavily-search|tavily-search]] → 实时搜索
- [[context7-mcp|context7]] → 技术文档查询
- [[neat-freak|洁癖]] → 会话后知识同步与文档洁癖整理
- [[skill-graph-auditor|Skill Graph Auditor]] → 每日技能体检与碎片化检测
- [[brain-maintenance|Brain Maintenance]] → Brain 持久记忆层维护
- [[memory-optimizer|Memory Optimizer]] → 三阶段记忆优化系统
- [[task-ledger-update|Task Ledger]] → 任务状态统一账本
- [[trend-aggregator|Trend Aggregator]] → 全网热点智能聚合
- [[proactive-agent|Proactive Agent]] → 主动伙伴与自主Cron
- [[superpowers|Superpowers]] → AI编程工作流框架
- [[orchestration-frontdoor-shared|Orchestration Frontdoor Shared]] → 跨工作空间文件编排共享核心

### 记忆系统
- [[memory-system|记忆系统]] → 六代理共享记忆架构
- [[evolution-rules|演化规则]] → 核心规则与执行检查点

### 进阶主题
- [[skill-graph-design|Skill Graph 设计]] → 如何构建知识网络
- [[error-patterns|错误模式]] → 常见错误与解决方案

---

## 📊 渐进式披露层级

| 层级 | 内容 | 使用场景 |
|------|------|---------|
| L1 | 本索引 | 快速定位方向 |
| L2 | 节点描述 (YAML) | 理解节点能力 |
| L3 | Wiki 链接 | 深入具体内容 |
| L4 | 段落 | 查看详细实现 |
| L5 | 全文 | 需要时完整读取 |

---

## 🔗 常用路径

### 路径1：读取微信文章
```
INDEX → [[wechat-reader-rules]]
  → Node.js 主版本
  → Python Fallback
  → 状态追踪
```

### 路径2：执行复杂任务
```
INDEX → [[skill-governor]]
  → decompose_task
  → optimize_cost
  → shadow_metrics
```

### 路径3：遵守核心规则
```
INDEX → [[evolution-rules]]
  → 铁律列表
  → 自动化机制
```

---

## 📝 更新日志

- 2026-04-30: 初始创建，基于 Skill Graph 理念
