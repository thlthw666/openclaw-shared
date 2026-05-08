---
description: 'AI技能包自动生成工具，将文档网站、GitHub仓库和PDF转换为Claude/Gemini/ChatGPT技能包。支持文档抓取、代码AST分析、多源融合冲突检测。


  触发场景：用户需要管理、创建、搜索技能时


  关键词：skill、seeker'
metadata:
  requires:
    commands:
    - bash
name: skill-seeker
---



# Skill Seeker - AI技能包自动生成工具

将文档网站、GitHub仓库和PDF自动转换为AI技能包，20-40分钟完成，支持Claude、Gemini、ChatGPT多平台。

## 参考文档索引

### 执行前准备

在执行核心功能前，先读取必要的上下文：
1. 检查相关配置文件
2. 读取用户偏好设置
3. 确认依赖项可用性



| 文档 | 描述 | 何时读取 |
|------|------|----------|
| [概述](references/概述.md) | 项目核心价值和功能定位 | 初次了解该工具时 |
| [核心功能](references/核心功能.md) | 文档网站抓取、GitHub仓库分析、PDF解析三大核心能力 | 了解支持的输入源时 |
| [安装方法](references/安装方法.md) | npm和pip安装、环境要求、依赖配置 | 部署工具时 |
| [使用方法](references/使用方法.md) | 从单源到多源融合的完整使用流程和命令参数 | 执行技能包生成时 |
| [配置文件结构](references/配置文件结构.md) | YAML配置文件的完整字段说明和示例 | 自定义生成配置时 |
| [Pro技巧](references/Pro技巧.md) | 增量更新、CI/CD集成、私有仓库、自定义模板等高级用法 | 需要高级功能时 |
| [输出结构](references/输出结构.md) | 生成的技能包目录结构和文件说明 | 理解输出格式时 |
| [环境变量](references/环境变量.md) | API Key、代理、缓存等环境变量配置 | 配置运行环境时 |
| [适用场景](references/适用场景.md) | 企业知识库、开源项目、API文档等典型使用场景 | 评估是否适用时 |
| [故障排查](references/故障排查.md) | 常见错误和解决方案 | 遇到问题时 |
| [资源链接](references/资源链接.md) | 官方文档、社区、相关项目链接 | 需要更多资料时 |
| [版本信息](references/版本信息.md) | 版本历史和更新日志 | 检查版本兼容性时 |
| [贡献指南](references/贡献指南.md) | 参与开源贡献的方式 | 参与开发时 |
| [完整工作流示例](references/完整工作流示例.md) | 从零到生成技能包的端到端示例 | 需要完整操作参考时 |
| [核心理念](references/核心理念.md) | 设计哲学和技术选型理由 | 理解设计决策时 |

需要详细信息时，根据上表按需读取对应的 references/ 文件。


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.