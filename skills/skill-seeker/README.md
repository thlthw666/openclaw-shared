# Skill Seeker 技能

## 技能信息

- **名称**: skill-seeker
- **版本**: 1.0.0
- **类型**: 工具封装
- **上游项目**: [Skill_Seekers](https://github.com/yusufkaraaslan/Skill_Seekers)

## 文件清单

```
skills/skill-seeker/
├── SKILL.md           # 完整技能文档（6400字）
├── QUICKSTART.md      # 快速入门指南（3700字）
├── install.sh         # 安装脚本
└── README.md          # 本文件
```

## 快速使用

### 查看完整文档

```bash
cat ~/.openclaw/workspace/skills/skill-seeker/SKILL.md
```

### 查看快速入门

```bash
cat ~/.openclaw/workspace/skills/skill-seeker/QUICKSTART.md
```

### 安装Skill Seeker

```bash
# 方式1：运行安装脚本
bash ~/.openclaw/workspace/skills/skill-seeker/install.sh

# 方式2：直接pip安装
pip install skill-seekers[all-llms]
```

## 什么是Skill Seeker？

Skill Seeker是一个自动化工具，可以将以下内容转换为AI技能包：

1. **文档网站** - 自动抓取并分类
2. **GitHub仓库** - AST代码分析
3. **PDF文件** - OCR文本提取

**核心特性**：
- ⏱️ 20-40分钟自动生成，而不是数小时手动工作
- 🔍 文档+代码冲突检测
- 🤖 支持Claude、Gemini、ChatGPT
- 🏢 企业级功能（私有仓库、CI/CD）

## 典型工作流

```bash
# 1. 安装
pip install skill-seekers

# 2. 抓取文档
skill-seekers scrape --config configs/react.json --enhance-local

# 3. 打包
skill-seekers package output/react/

# 4. 使用react.zip
```

## 适用场景

- ✅ 快速学习新框架（为AI生成完整知识库）
- ✅ 内部项目文档化（文档+代码统一）
- ✅ 开源项目分析（发现文档差距）
- ✅ 团队知识共享（单一真理源）

## 技能激活

当用户提到以下内容时，使用本技能：

- "生成AI技能包"
- "抓取文档网站"
- "分析GitHub仓库"
- "提取PDF文档"
- "文档和代码对比"
- "为AI创建知识库"

## 相关资源

- 官方网站：https://skillseekersweb.com/
- GitHub：https://github.com/yusufkaraaslan/Skill_Seekers
- PyPI：https://pypi.org/project/skill-seekers/

---

*创建时间：2026-02-13*
*微信文章来源：https://mp.weixin.qq.com/s/YcD3LkfBOkEoQV1rVJem7g*
