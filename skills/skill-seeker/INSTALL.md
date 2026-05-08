# Skill Seeker 安装记录

## 📦 安装状态

- **技能名称**: skill-seeker
- **版本**: v2.7.4 (基于官方仓库)
- **安装日期**: 2026-02-13
- **安装方式**: 手动创建 OpenClaw Skill

## 📂 技能结构

```
skills/skill-seeker/
├── SKILL.md          # 完整使用指南（5.5K，中文）
├── QUICKSTART.md     # 快速参考（1K）
├── skill.json        # 技能元数据
├── INSTALL.md        # 本文件
└── reference/        # 官方仓库完整副本（11MB）
    ├── README.md
    ├── README.zh-CN.md
    ├── QUICKSTART.md
    ├── configs/      # 预设配置文件
    ├── src/          # 源代码
    ├── docs/         # 完整文档
    └── examples/     # 示例
```

## ⚙️ 系统要求

**注意**: 当前 OpenClaw 环境**没有安装 pip**，因此无法直接安装 `skill-seekers` Python 包。

### 推荐安装方式

1. **在宿主机安装** (OpenClaw 容器外)
```bash
pip3 install skill-seekers
```

2. **使用 Docker** (已提供 Dockerfile)
```bash
cd ~/.openclaw/workspace/skills/skill-seeker/reference
docker build -t skill-seekers .
docker run -it skill-seekers
```

3. **从源码运行** (需要 Python 3.10+)
```bash
cd ~/.openclaw/workspace/skills/skill-seeker/reference
python3 -m pip install --user -e .
```

## 🚀 快速开始

### 如果已安装 skill-seekers

```bash
# 1. 使用预设配置
skill-seekers scrape --config ~/.openclaw/workspace/skills/skill-seeker/reference/configs/react.json

# 2. 增强（可选，60秒）
skill-seekers enhance output/react/

# 3. 打包
skill-seekers package output/react/

# 4. 上传到 Claude
skill-seekers upload react.zip
```

### 如果没有安装（使用源码）

```bash
cd ~/.openclaw/workspace/skills/skill-seeker/reference

# 查看可用预设
ls configs/

# 运行示例
python3 -m src.skill_seekers.cli scrape --config configs/react.json
```

## 📖 官方文档

完整文档已包含在 `reference/` 目录：

- **README.md** - 英文完整文档（72KB）
- **README.zh-CN.md** - 中文完整文档（59KB）
- **QUICKSTART.md** - 快速开始指南
- **docs/** - 详细文档目录
  - 配置文件说明
  - API 参考
  - 高级用法
  - 故障排查

## 🎯 核心功能

### 1. 文档抓取
```bash
skill-seekers scrape --name react --url https://react.dev/
```

### 2. GitHub 仓库分析
```bash
skill-seekers unified --config configs/react_unified.json
```

### 3. PDF 处理
```bash
skill-seekers scrape --pdf /path/to/document.pdf --name mydoc
```

### 4. 冲突检测
自动检测文档和代码之间的不一致：
```bash
skill-seekers unified --config configs/django_unified.json
# 输出会标记冲突 ⚠️
```

## 🔧 配置示例

### 基础文档抓取
```json
{
  "name": "myframework",
  "base_url": "https://myframework.dev/",
  "start_url": "https://myframework.dev/docs",
  "max_pages": 100
}
```

### 统一多源（文档+GitHub）
```json
{
  "name": "myproject",
  "sources": [
    {
      "type": "docs",
      "base_url": "https://myproject.dev/",
      "max_pages": 100
    },
    {
      "type": "github",
      "repo": "org/myproject",
      "branch": "main"
    }
  ],
  "conflict_detection": true
}
```

## 🌟 预设配置清单

在 `reference/configs/` 目录：

- `godot.json` - Godot 游戏引擎
- `react.json` - React 框架
- `vue.json` - Vue.js 框架
- `django.json` - Django Web 框架
- `fastapi.json` - FastAPI 框架
- `react_unified.json` - React 文档+代码统一
- `django_unified.json` - Django 文档+代码统一
- `fastapi_unified.json` - FastAPI 文档+代码统一
- `godot_unified.json` - Godot 文档+代码统一

## 📊 使用统计

根据官方数据：

- **时间节省**: 20-40 分钟 vs 数小时手动工作
- **llms.txt 加速**: 速度提升 10 倍
- **PDF 并行处理**: 速度提升 3 倍
- **智能缓存**: 重复运行速度提升 50%
- **测试通过**: 1200+ 单元测试

## 🔗 相关链接

- **官方仓库**: https://github.com/yusufkaraaslan/Skill_Seekers
- **PyPI**: https://pypi.org/project/skill-seekers/
- **官网**: https://skillseekersweb.com/
- **Twitter**: https://x.com/_yUSyUS_

## ⚠️ 重要提示

1. **环境限制**: 当前 OpenClaw 容器没有 pip，需要在宿主机或 Docker 中使用
2. **API Keys**: 如需上传功能，设置对应的环境变量：
   - `ANTHROPIC_API_KEY` (Claude)
   - `GOOGLE_API_KEY` (Gemini)
   - `OPENAI_API_KEY` (ChatGPT)
3. **GitHub Token**: 可选，但推荐设置以提高速率限制：
   - `GITHUB_TOKEN=your_github_token`

## 🎓 学习路径

1. **快速入门** - 阅读 `QUICKSTART.md`
2. **完整指南** - 阅读 `SKILL.md`
3. **官方文档** - 查看 `reference/README.zh-CN.md`
4. **配置示例** - 研究 `reference/configs/`
5. **源码学习** - 探索 `reference/src/`

## 💡 使用建议

### 对于 OpenClaw 用户

由于当前环境没有 pip，建议：

1. **文档参考** - 直接查看 `reference/` 中的完整文档和示例
2. **配置模板** - 复用 `reference/configs/` 中的预设配置
3. **外部运行** - 在宿主机安装并运行，结果复制回工作空间

### 对于技能创建者

Skill Seeker 本身就是一个**创建 AI 技能的工具**，可以用它来：

- 为任何技术栈生成 OpenClaw Skills
- 从现有文档快速创建知识库
- 分析开源项目并提取 API
- 为团队项目生成统一文档

---

**状态**: ✅ 技能已创建，完整文档和参考资料已就位  
**限制**: ⚠️ 需要在支持 pip 的环境中安装 Python 包  
**建议**: 📖 先阅读文档，理解工作原理，再决定安装方式

*安装完成时间: 2026-02-13 13:29 UTC*
