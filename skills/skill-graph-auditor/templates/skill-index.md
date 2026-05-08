---
name: "{skill_name}"
description: "{一句话描述，150字以内，说清这个 skill 做什么}"
---

# {Skill 标题}

{2-3 句话概述核心价值。不要罗列功能，要说清"这个 skill 解决什么问题"。}

## 参考文档索引

| 文档 | 描述 | 何时读取 |
|------|------|----------|
| [快速开始](references/quickstart.md) | {语义提炼的一句话，说清这个文件包含什么} | {agent 在什么场景下应该读取} |
| [架构说明](references/architecture.md) | {同上} | {同上} |
| [配置参考](references/config.md) | {同上} | {同上} |
| [故障排查](references/troubleshooting.md) | {同上} | {同上} |

需要详细信息时，根据上表按需读取对应的 references/ 文件。

---

## Description 质量标准

碎片文件的 description 是整个索引体系的关键。质量要求：

1. 必须是语义提炼，不是机械截取前 N 个字符
2. 80 字以内，一句话说清文件包含什么
3. agent 读完 description 就能判断"我当前的任务需不需要读这个文件"
4. 不包含 markdown 语法（代码块、列表符号、加粗标记）
5. 不包含 emoji 或特殊字符

好的 description 示例：
- ✅ "Docker 部署、本地 Python 运行、Windows 绿色版三种安装方式"
- ✅ "检测破折号过度使用、三段式法则、AI 特有词汇等语法层面的 AI 痕迹"
- ❌ "- Docker & Docker Compose - Git - LLM API密钥"（机械截取）
- ❌ "```python gateway config.get"（包含代码块语法）
- ❌ "涵盖：❌ 避免：凭感觉买卖"（包含 emoji 和列表符号）
