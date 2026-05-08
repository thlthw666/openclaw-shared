---
description: Comprehensive OpenClaw skills management and discovery tool. Browse,
  search, install, and manage all available OpenClaw skills from clawhub.com with
  detailed categorization and ratings.
metadata:
  requires:
    commands:
    - node
name: awesome-openclaw-skills
---



# Awesome OpenClaw Skills 🦞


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


## 🌟 技能概述

Awesome OpenClaw Skills 是一个全面的 OpenClaw 技能管理和发现工具，帮助您浏览、搜索、安装和管理来自 clawhub.com 的所有可用技能。

## 🚀 主要功能

### 🔍 技能发现
- **搜索技能**: 按关键词搜索技能
- **分类浏览**: 按类别浏览技能
- **技能评分**: 查看技能评分和下载量
- **技能详情**: 获取详细的技能说明

### 📦 技能管理
- **安装技能**: 一键安装新技能
- **更新技能**: 更新已安装的技能到最新版本
- **卸载技能**: 安全卸载不需要的技能
- **版本管理**: 指定特定版本安装

### 📊 状态监控
- **技能列表**: 显示所有已安装技能
- **健康检查**: 检查技能运行状态
- **依赖关系**: 管理技能依赖
- **配置管理**: 统一管理技能配置

## 🛠️ 使用方法

### 搜索技能
```bash
# 搜索特定关键词的技能
.skill search "weather"

# 按类别搜索
.skill search --category "productivity"

# 显示评分最高的技能
.skill search --top-rated
```

### 管理技能
```bash
# 列出所有技能
.skill list

# 列出已安装技能
.skill list --installed

# 安装技能
.skill install skill-name

# 更新技能
.skill update skill-name

# 卸载技能
.skill uninstall skill-name
```

### 技能信息
```bash
# 查看技能详情
.skill info skill-name

# 查看技能依赖
.skill deps skill-name

# 检查技能状态
.skill status skill-name
```

## 📚 技能分类

### 🌐 网络与通信
- **bird**: X/Twitter 客户端
- **discord**: Discord 集成
- **slack**: Slack 集成
- **telegram**: Telegram 客户端
- **feishu**: 飞书集成

### 📄 文档与笔记
- **notion**: Notion 集成
- **obsidian**: Obsidian 笔记
- **apple-notes**: Apple Notes
- **apple-reminders**: Apple 提醒事项

### 🎵 娱乐与媒体
- **spotify-player**: Spotify 播放器
- **sonoscli**: Sonos 音响控制
- **sag**: TTS 语音合成

### 🔧 开发与工具
- **github**: GitHub 集成
- **coding-agent**: 代码生成助手
- **skill-creator**: 技能创建工具

### 🏠 智能家居
- **openhue**: Philips Hue 控制
- **things-mac**: macOS 系统信息

### 📊 数据分析
- **model-usage**: 模型使用统计
- **session-logs**: 会话日志管理

## 🔧 配置文件

技能配置存储在 `~/.openclaw/awesome-skills.json`:

```json
{
  "registry": "https://clawhub.com",
  "skills_dir": "/home/node/.openclaw/workspace/skills",
  "auto_update": true,
  "categories": {
    "network": ["bird", "discord", "slack", "telegram"],
    "productivity": ["notion", "obsidian", "trello"],
    "entertainment": ["spotify-player", "sonoscli"],
    "development": ["github", "coding-agent"],
    "smart-home": ["openhue", "things-mac"]
  }
}
```

## 🎯 推荐技能

### 🔥 热门技能
1. **bird** - X/Twitter 客户端 (⭐ 4.5)
2. **notion** - Notion 集成 (⭐ 4.3)
3. **coding-agent** - 代码生成助手 (⭐ 4.2)
4. **weather** - 天气查询 (⭐ 4.1)
5. **github** - GitHub 集成 (⭐ 4.0)

### 👶 适合新手
1. **weather** - 简单易用
2. **summary** - 文本摘要工具
3. **gifgrep** - GIF 搜索工具
4. **session-logs** - 会话管理
5. **model-usage** - 使用统计

### ⚡ 高级用户
1. **coding-agent** - 编程助手
2. **clawbridge** - 网桥技能
3. **autonomous-brain** - 自治大脑
4. **healthcheck** - 系统健康检查
5. **skill-creator** - 技能创建

## 🎨 贡献指南

### 贡献新技能
1. Fork 本技能仓库
2. 添加新技能到相应分类
3. 编写技能说明文档
4. 提交 Pull Request

### 技能开发
参考 [skill-creator](https://clawhub.com/skill-creator) 技能来创建新的 OpenClaw 技能。

## 📞 支持与反馈

- 🐛 **Bug 报告**: 在 GitHub Issues 中提交
- 💡 **功能建议**: 在讨论区提出想法
- 📧 **联系**: 通过 clawhub.com 联系

## 📜 许可证

MIT License - 详见 LICENSE 文件

---

*让 OpenClaw 技能世界更加精彩！* 🦞✨

## Out of Scope

本技能**不适用**于以下场景：
- 需要实时交互或人工判断的复杂决策
- 超出技能明确定义范围的任务
- 需要其他专用技能或工具的场景

遇到不适用场景时，应主动告知用户并推荐合适的替代方案。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.