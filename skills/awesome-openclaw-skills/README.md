# Awesome OpenClaw Skills 🦞

## 安装

### 前置要求
1. 安装 Node.js (v16+)
2. 安装 ClawHub CLI:
```bash
npm install -g clawhub --prefix ~/.npm-global
export PATH="$HOME/.npm-global/bin:$PATH"
```

### 安装技能
```bash
# 在技能目录中
cd /home/node/.openclaw/workspace/skills/awesome-openclaw-skills
chmod +x skill-manager.js

# 创建快捷方式
echo 'alias skill="node /home/node/.openclaw/workspace/skills/awesome-openclaw-skills/skill-manager.js"' >> ~/.bashrc
source ~/.bashrc
```

## 🚀 快速开始

### 搜索技能
```bash
skill search "weather"
skill search "notion" --top-rated
skill search --category network
```

### 列出技能
```bash
skill list                    # 所有技能
skill list --installed        # 已安装技能
```

### 管理技能
```bash
skill install weather          # 安装天气技能
skill update weather           # 更新技能
skill uninstall weather        # 卸载技能
skill update-all               # 更新所有技能
```

### 获取信息
```bash
skill info weather             # 查看技能详情
skill health                   # 系统健康检查
skill featured                 # 推荐技能列表
```

## 📚 技能分类

### 🌐 网络与通信
- **bird** - X/Twitter 客户端
- **discord** - Discord 集成
- **slack** - Slack 集成
- **telegram** - Telegram 客户端
- **feishu** - 飞书集成

### 📄 文档与笔记
- **notion** - Notion 集成
- **obsidian** - Obsidian 笔记
- **apple-notes** - Apple Notes
- **apple-reminders** - Apple 提醒事项

### 🎵 娱乐与媒体
- **spotify-player** - Spotify 播放器
- **sonoscli** - Sonos 音响控制
- **sag** - TTS 语音合成

### 🔧 开发与工具
- **github** - GitHub 集成
- **coding-agent** - 代码生成助手
- **skill-creator** - 技能创建工具

### 🏠 智能家居
- **openhue** - Philips Hue 控制
- **things-mac** - macOS 系统信息

### 🔧 实用工具
- **weather** - 天气查询
- **summary** - 文本摘要工具
- **gifgrep** - GIF 搜索工具
- **model-usage** - 模型使用统计

## ⭐ 推荐技能

### 🔥 热门技能
1. **bird** - X/Twitter 客户端
2. **notion** - Notion 集成
3. **coding-agent** - 代码生成助手
4. **weather** - 天气查询
5. **github** - GitHub 集成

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

## 🛠️ 配置

配置文件位置: `~/.openclaw/awesome-skills.json`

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
    "smart-home": ["openhue", "things-mac"],
    "utilities": ["weather", "summary", "gifgrep"]
  }
}
```

## 🎨 开发

### 技能结构
```
awesome-openclaw-skills/
├── SKILL.md              # 技能说明
├── skill-manager.js       # 主程序
├── package.json          # 包配置
├── README.md             # 使用说明
└── config/               # 配置文件
```

### 贡献
1. Fork 本技能
2. 创建功能分支
3. 提交 Pull Request
4. 等待审核

## 📞 支持

- 🐛 Bug 报告: GitHub Issues
- 💡 功能建议: 讨论区
- 📧 联系: clawhub.com

## 📜 许可证

MIT License

---

*让 OpenClaw 技能世界更加精彩！* 🦞✨