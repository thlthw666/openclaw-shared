---
description: '微信公众号文章阅读器，支持绕过验证获取文章内容，并提供文本提取和总结功能。


  触发场景：用户明确请求此功能时


  关键词：wechat、reader'
metadata:
  openclaw:
    requires:
    - browser
    version: 1.0.0
name: wechat-reader
---


# 微信公众号文章阅读器 📱

## 🌟 概述

### 执行前准备

在执行核心功能前，先读取必要的上下文：
1. 检查相关配置文件
2. 读取用户偏好设置
3. 确认依赖项可用性



专为微信公众号文章设计的阅读工具，能够绕过常见的访问限制，提取和总结文章内容，为用户提供完整的阅读体验。

## 🎯 核心功能

### 📰 文章提取
- **🔍 智能解析**: 自动识别文章结构和内容
- **🚫 绕过验证**: 处理微信的访问限制和验证码
- **📝 文本提取**: 提取纯文本内容便于阅读
- **🖼️ 图片处理**: 提取图片链接和说明

### 🧠 内容分析
- **📊 文章总结**: AI智能生成文章摘要
- **🏷️ 标签提取**: 自动提取关键词和标签
- **📈 重点标注**: 识别文章重点内容
- **💡 要点整理**: 提炼核心观点和要点

### 📱 多平台适配
- **🌐 网页版**: 支持微信公众号网页版
- **📱 移动端**: 适配移动端页面结构
- **💬 分享版**: 处理分享链接格式

## 🚀 使用方法

### 基础阅读
```bash
# 读取单篇文章
skill wechat read "https://mp.weixin.qq.com/s/xxx"

# 智能总结
skill wechat summary "https://mp.weixin.qq.com/s/xxx"

# 提取要点
skill wechat extract "https://mp.weixin.qq.com/s/xxx" --keypoints
```

### 批量处理
```bash
# 批量读取文章列表
skill wechat list "文章URL列表"

# 订阅号文章跟踪
skill wechat follow "公众号名称"
```

### 高级功能
```bash
# 提取图片
skill wechat images "https://mp.weixin.qq.com/s/xxx"

# 导出格式化内容
skill wechat export "https://mp.weixin.qq.com/s/xxx" --markdown

# 搜索相关文章
skill wechat search "关键词" --source=wechat
```

## 🔧 技术特色

### 🛡️ 反爬虫对策
- **🤖 用户代理**: 模拟真实浏览器行为
- **⏱️ 延时控制**: 智能调整访问频率
- **🔄 重试机制**: 自动处理临时失败
- **🎭 头部伪装**: 模拟微信客户端请求

### 📊 内容处理
- **🧹 内容清洗**: 去除广告和无关信息
- **📐 格式保持**: 保持原文结构
- **🔤 编码处理**: 正确处理中文编码
- **🔗 链接修复**: 修复相对链接地址

## 📋 支持的内容类型

### 📝 文章类型
- ✅ 普通文章
- ✅ 图文消息
- ✅ 专题长文
- ✅ 技术分享
- ✅ 新闻资讯

### 🎨 特殊内容
- 📸 图片描述
- 🎵 音频内容
- 🎥 视频信息
- 📊 数据图表
- 🔗 链接卡片

## 💡 使用场景

### 📚 知识管理
- 收藏重要文章
- 提取关键信息
- 建立知识库
- 内容分类整理

### 🔍 研究分析
- 行业资讯收集
- 竞品分析跟踪
- 趋势观察研究
- 数据信息提取

### 📱 内容创作
- 灵感素材收集
- 写作参考整理
- 热点话题跟踪
- 内容二次创作

## 🎯 实际应用

### 对您OpenClaw使用价值的帮助：

#### 📚 **知识图谱增强**
- 自动将微信文章内容加入知识图谱
- 提取实体和关系，丰富知识库
- 实现微信内容与MCP笔记同步

#### 🤖 **AI助手能力**  
- 丰富AI的知识来源
- 提高对中文内容的理解
- 增强信息检索能力

#### 📊 **分析能力**
- 跟踪目标公众号动态
- 分析文章内容和趋势
- 提炼有价值的业务信息

## ⚙️ 配置选项

### 🌐 访问设置
```bash
# 配置访问延迟
skill wechat config delay 3

# 设置用户代理
skill wechat config agent "Mozilla/5.0..."

# 配置重试次数
skill wechat config retry 3
```

### 📝 输出格式
```bash
# 设置输出格式
skill wechat config format markdown
skill wechat config format text
skill wechat config format json
```

## 🔍 更新日志

### v1.0.0 (2026-02-08)
- ✅ 基础文章读取功能
- ✅ 绕过验证机制
- ✅ 内容提取和总结
- ✅ 智能要点提取

---

## 反模式（Anti-Patterns）

### ❌ 微信文章直接用 browser 而非 wechat-reader

**失败场景**：
用户要求阅读微信文章时，直接调用 browser 工具而非专用的 wechat-reader 技能。

**根因**：
- 没有执行"资产优先"检查
- URL 模式匹配未触发技能推荐
- 规则在文件里但未被执行

**正确做法**：
1. 任务执行前先调用 `rule_enforcer.py` 检查
2. 识别 `mp.weixin.qq.com` 域名时强制推荐 wechat-reader
3. 只有在 wechat-reader 失败后才回退到 browser

**触发条件**：
- 当遇到 `mp.weixin.qq.com` 链接时
- 避免直接使用 browser 工具
- 优先使用专用技能而非通用工具

**来源**：失败驱动学习（2026-05-01，重复失败 3 次）

---

**📱 微信文章阅读器 - 让知识获取更便捷！**


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.