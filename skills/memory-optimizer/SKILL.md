---
description: '基于SimplerMem论文的三阶段记忆优化系统，提供时间归一化、密度过滤和语义压缩功能。


  触发场景：用户需要记忆管理、优化、搜索时


  关键词：memory、optimizer'
metadata:
  requires:
    commands:
    - python3
name: memory-optimizer
---



# memory-optimizer

优化 AI 会话记忆，提升 token 效率与检索精度。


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


## 参考文档索引

| 文档 | 描述 | 何时读取 |
|------|------|----------|
| [使用方法](references/-使用方法.md) | CLI 命令参考与参数说明。 | 需要手动执行分析或优化时。 |
| [实现原理](references/-实现原理.md) | 三阶段压缩逻辑深度解析。 | 调试优化效果或理解机制时。 |
| [触发条件](references/-触发条件.md) | 自动巡检与压缩的阈值设定。 | 配置自动化策略时。 |
| [工作流集成](references/-工作流集成.md) | 接入 heartbeat 与定时任务。 | 维护系统稳定性时。 |
| [注意事项](references/-注意事项.md) | 风险控制与数据安全。 | 执行大规模合并或清理前。 |
| [快速示例](references/-快速示例.md) | 常用操作一键模板。 | 快速起手时。 |

需要详细信息时，根据上表按需读取对应的 references/ 文件。


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.