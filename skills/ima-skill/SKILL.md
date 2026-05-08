---
description: 'IMA 系统核心集成技能，负责跨平台、跨模块的调度与执行。


  触发场景：用户需要管理、创建、搜索技能时


  关键词：ima、skill'
metadata: {}
name: ima-skill
---



# ima-skill

IMA 核心调度引擎。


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
| [Setup](references/Setup.md) | 环境与依赖配置。 | 首次安装或迁移环境时。 |
| [API 模板](references/API-调用模板.md) | 请求与响应的结构化参考。 | 编写调用逻辑或新增模块时。 |
| [决策表](references/模块决策表.md) | 动态路由与执行策略。 | 复杂任务分配时。 |
| [注意事项](references/注意事项.md) | 性能约束与异常处理。 | 生产环境大规模运行前。 |
| [凭证预检](references/凭证预检.md) | 调用前的授权与令牌检查。 | 请求频繁失败或首次接入时。 |

需要详细信息时，根据上表按需读取对应的 references/ 文件。


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.