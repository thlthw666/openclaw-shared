---
description: 'OpenClaw网关管理与维护技能。覆盖配置管理、模型切换、代理管理、权限控制、健康检查、故障排查等全部运维操作。


  触发场景：用户明确请求此功能时


  关键词：openclaw、admin'
metadata: {}
name: openclaw-admin
---



# OpenClaw Administration Skill

OpenClaw网关的综合管理工具包，覆盖配置、模型、代理、权限、监控、故障排查全链路。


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
| [Quick Reference](references/Quick-Reference.md) | 常用命令速查表：状态检查、配置查看、模型修改、代理列表 | 需要快速找到某个命令时 |
| [Core Capabilities](references/Core-Capabilities.md) | 配置管理、模型配置、权限管理、代理管理、健康监控、故障排查的完整操作指南 | 执行具体运维操作时 |
| [Advanced Operations](references/Advanced-Operations.md) | 热重载配置、环境变量管理、Cron任务管理 | 需要高级运维操作时 |
| [Reference Documentation](references/Reference-Documentation.md) | 指向配置参考、模型提供商、故障排查、API参考的文档链接 | 需要查阅详细参考文档时 |
| [Best Practices](references/Best-Practices.md) | 备份优先、隔离测试、完整patch、变更监控等6条最佳实践 | 执行变更前确认规范时 |
| [Security Guidelines](references/Security-Guidelines.md) | API密钥保护、allowFrom限制、requireMention、权限审计 | 涉及安全配置时 |
| [运维复盘记录](references/运维复盘记录-Operations-Review.md) | 服务管理、端口冲突、模型配置、飞书配置、常见问题排查的实战经验 | 排查历史遇到过的问题时 |
| [User-Learned Best Practices](references/UserLearned-Best-Practices-Constraints.md) | 用户反馈沉淀的运维规则和Kimi配置经验 | 处理Kimi proxy或特殊配置时 |

需要详细信息时，根据上表按需读取对应的 references/ 文件。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.

### User Preferences
- 排查连接失败优先检查端口监听状态（ss -tlnp），再溯源启动脚本
- 本地代理服务应托管给 systemd 而非手动 nohup 启动
- 一次性列出所有代理的 model 配置：python3 -c "import json; d=json.load(open(openclaw.json)); [print(a[id], a.get(model,{}).get(primary)) for a in d[agents][list]]"
- session ordering conflict 通常是模型解析失败的连带症状，优先排查模型配置而非 session 状态
- 换模型统一用 switch_model.py，不要手动编辑 openclaw.json
- 换模型前先 --check 确认端点连通，再 --list 确认当前配置
- 换模型后用 --list 验证结果
- 排查代理"断线"时先区分模型链故障与代理进程故障。

### Known Fixes & Workarounds
- start-kimi-proxy.sh 路径从 /home/node/.openclaw/ 修正为 /root/.openclaw/
- 创建 /etc/systemd/system/kimi-proxy.service 并 enable，确保重启后自动拉起
- 排查代理模型时先用 python3 检查 openclaw.json agents.list 各代理的 model 字段
- 修改模型应在 openclaw.json agents.list 对应代理条目中修改，config.json 优先级更低
- 修改后必须 gateway restart 才能生效，仅改文件不够
- 连续 401 Unauthorized / Invalid token 优先按 provider/token 鉴权故障排查，不要先重启代理。

### Custom Instruction Injection

当代理会话仍在更新但用户体感像断线时，先检查 session 是否活着、再检查模型链 fallback 与鉴权状态，最后再判断是否需要网关层操作。