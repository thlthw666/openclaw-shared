---
metadata: {}
---
# browser-use-agent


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


## 用途
使用 Browser Use 0.12 实现视觉优先的浏览器自动化，绕过验证码、反爬虫等限制。

## 核心能力
- 视觉识别：不依赖 DOM selector，直接看截图定位元素
- 自我修复：执行失败自动重试
- 反爬虫绕过：模拟真人操作
- Token 优化：截图 + 简化 DOM，用量减半

## 使用场景
- 需要验证码的网站（如微信文章）
- 动态加载的页面（如电商平台）
- 反爬虫严格的网站（如社交媒体）

## 调用方式
```bash
python3 scripts/browser_use_agent.py --task "任务描述" --url "目标URL"
```

## 依赖
- browser-use >= 0.12.0
- openai (或其他 LLM provider)

## 安装
```bash
# 系统环境可能需要 --break-system-packages
pip install browser-use --break-system-packages

# 如果遇到 rich 包冲突
pip install browser-use --break-system-packages --ignore-installed rich
```

## 示例
```bash
# 读取需要验证码的微信文章
python3 scripts/browser_use_agent.py \
  --task "读取这篇微信文章的完整内容" \
  --url "https://mp.weixin.qq.com/s/xxx"
```

## 注意事项
- 首次使用需要安装依赖：`pip install browser-use`
- 需要配置 LLM API Key（默认使用 OpenAI）
- 执行时间较长（视觉识别 + 自我修复）


## Out of Scope

本技能**不适用**于以下场景：
- 需要实时交互或人工判断的复杂决策
- 超出技能明确定义范围的任务
- 需要其他专用技能或工具的场景

遇到不适用场景时，应主动告知用户并推荐合适的替代方案。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.