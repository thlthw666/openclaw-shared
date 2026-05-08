# Skill Seeker 快速入门

⚡ 3步创建AI技能包

## 🚀 快速开始

### 前提条件

确保已安装Python 3.10+和pip：

```bash
python3 --version
pip --version
```

### 第1步：安装Skill Seeker

```bash
# 基础安装（仅Claude支持）
pip install skill-seekers

# 或安装所有平台支持
pip install skill-seekers[all-llms]
```

### 第2步：选择使用方式

#### 方式A：使用预设配置（最简单）

```bash
# Godot引擎
skill-seekers scrape --config configs/godot.json

# React
skill-seekers scrape --config configs/react.json

# Vue.js
skill-seekers scrape --config configs/vue.json
```

#### 方式B：交互式模式

```bash
skill-seekers scrape --interactive
```

跟随提示输入：
- 项目名称
- 文档URL
- 最大页面数（建议先用20测试）

#### 方式C：快速命令

```bash
skill-seekers scrape --name myproject --url https://docs.myproject.org/
```

#### 方式D：统一多源（推荐 - 文档+代码）

```bash
# 组合文档和GitHub代码
skill-seekers unified --config configs/react_unified.json
```

**自动检测文档和代码冲突！**

### 第3步：增强SKILL.md（推荐）

```bash
# 本地增强（无需API密钥）
skill-seekers enhance output/godot/
```

⏱️ 仅需60秒，显著提升质量！

### 第4步：打包技能

```bash
skill-seekers package output/godot/
```

✅ **完成！** 现在你有了`godot.zip`可以上传到Claude使用。

## 📋 预设配置列表

```bash
# Godot引擎
skill-seekers scrape --config configs/godot.json

# React
skill-seekers scrape --config configs/react.json

# Vue.js
skill-seekers scrape --config configs/vue.json

# Django
skill-seekers scrape --config configs/django.json

# FastAPI
skill-seekers scrape --config configs/fastapi.json

# 统一多源（NEW！）
skill-seekers unified --config configs/react_unified.json
skill-seekers unified --config configs/django_unified.json
skill-seekers unified --config configs/fastapi_unified.json
skill-seekers unified --config configs/godot_unified.json
```

## ⚡ 使用现有数据（超快！）

如果已经抓取过一次：

```bash
skill-seekers scrape --config configs/godot.json

# 提示时选择：
✓ Found existing data: 245 pages
Use existing data? (y/n): y

# 几秒内完成！
```

或使用`--skip-scrape`直接跳过抓取：

```bash
skill-seekers scrape --config configs/godot.json --skip-scrape
```

## 🎯 完整推荐工作流

```bash
# 1. 安装（一次性）
pip install skill-seekers

# 2. 抓取React文档并进行本地增强
skill-seekers scrape --config configs/react.json --enhance-local
# 等待15-30分钟（抓取）+ 60秒（增强）

# 3. 打包
skill-seekers package output/react/

# 4. 在Claude中使用react.zip！
```

**替代方案：分步增强**

```bash
# 2a. 仅抓取（无增强）
skill-seekers scrape --config configs/react.json

# 2b. 稍后增强
skill-seekers enhance output/react/

# 3. 打包
skill-seekers package output/react/
```

## 💡 Pro技巧

### 1. 小范围测试优先

编辑配置文件：

```json
{
  "max_pages": 20  // 仅测试20页
}
```

### 2. 即时重建

```bash
# 首次抓取后，可以即时重建：
skill-seekers scrape --config configs/react.json --skip-scrape
```

### 3. 创建自定义配置

```bash
# 复制预设
cp configs/react.json configs/myframework.json

# 编辑它
nano configs/myframework.json

# 使用它
skill-seekers scrape --config configs/myframework.json
```

### 4. 导出到不同平台

```bash
# Claude AI（默认）
skill-seekers package output/react/

# Google Gemini
skill-seekers package output/react/ --target gemini

# OpenAI ChatGPT
skill-seekers package output/react/ --target openai

# Generic Markdown
skill-seekers package output/react/ --target markdown
```

## 📁 输出结构

```
output/
├── godot_data/          # 原始抓取数据（可重用！）
└── godot/               # 技能包
    ├── SKILL.md        # 包含真实代码示例！
    └── references/     # 组织好的文档
```

## ❓ 需要帮助？

查看 **SKILL.md** 获取：
- 完整文档
- 配置文件结构
- 故障排查
- 高级用法

## 🎮 开始吧！

```bash
# Godot
skill-seekers scrape --config configs/godot.json

# 或交互式
skill-seekers scrape --interactive
```

就这样！🚀

---

## 常见问题

### Q: 我没有预设配置文件怎么办？
A: 使用`--interactive`模式或`--name`和`--url`参数快速创建。

### Q: 抓取时间太长怎么办？
A: 
- 使用`--max-pages`限制页面数
- 检查是否有llms.txt文件（快10倍）
- 首次测试用20页

### Q: 需要API密钥吗？
A: 
- 抓取和打包：**不需要**
- 增强功能：可选（`--enhance-local`无需API密钥）
- 自动上传：需要相应平台的API密钥

### Q: 如何处理私有GitHub仓库？
A: 设置环境变量`GITHUB_TOKEN`

### Q: 如何查看抓取进度？
A: 工具会实时显示进度条和已抓取页面数

---

*最后更新：2026-02-13*
