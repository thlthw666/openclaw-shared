---
title: "User-Learned Best Practices"
description: "用户反馈沉淀的运维规则和Kimi配置经验"
---

## User-Learned Best Practices & Constraints

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.

### Evolution 2026-02-15: OpenClaw 配置与故障排查规则

**类型**: 文档增强 (enhancement)  
**来源**: 用户提供的运维文档  
**影响**: 大幅提升故障排查效率，提供标准化的运维操作指南

**新增内容概览**:

| 章节 | 内容 |
|------|------|
| 1. 服务管理 | systemctl 操作、日志查看命令 |
| 2. 端口冲突解决 | netstat/lsof/docker 端口管理 |
| 3. 模型配置 | openclaw models CLI、Python 脚本修改 |
| 4. 代理管理 | agents list、bindings 配置格式 |
| 5. 飞书配置 | 账号配置、Pairing 用户授权 |
| 6. 配置文件管理 | 备份/恢复/验证流程 |
| 7. 常见问题排查 | 消息无回复、路由错误、配置无效诊断 |
| 8. 批量操作脚本 | 修改模型、添加 bindings 模板 |
| 9. 关键配置路径 | 所有重要文件位置速查 |
| 10. 重要提示 | 5条运维最佳实践 |

**关键要点**:
- ✅ 修改配置后必须重启服务
- ✅ bindings 配置格式严格，不支持 `account`、`peer` 等字段
- ✅ 用户授权是必需的，未授权用户无法收到回复
- ✅ 配置文件使用 JSON 格式
- ✅ 备份配置文件再进行重大修改

**文件位置**:
- evolution.json: `~/.openclaw/workspace/skills/openclaw-admin/evolution.json`
- 更新记录: 运维复盘记录章节 (2026-02-15)
