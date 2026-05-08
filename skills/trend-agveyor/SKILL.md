---
description: 'TrendRadar风格的热点聚合工具依赖包。支持多平台热点监控、数据分析、智能推送。包含HTTP客户端、HTML解析、中文分词、数据可视化等完整技术栈。


  触发场景：用户明确请求此功能时


  关键词：trend、agveyor'
metadata: {}
name: trend-agveyor
---



# Trend-Agveyor - 热点聚合依赖包

TrendRadar风格的热点智能聚合器依赖集合。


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


## 包含组件

- **HTTP客户端**: aiohttp, requests
- **HTML解析**: beautifulsoup4, lxml
- **数据处理**: pandas, numpy, pyyaml
- **中文分析**: jieba, jieba-analyse
- **可视化**: matplotlib, seaborn
- **Web服务**: fastapi, uvicorn
- **任务调度**: apscheduler
- **缓存**: redis
- **监控**: prometheus-client

## 使用说明

安装依赖：
```bash
pip install -r requirements.txt
```

## 相关技能

- trend-aggregator: 完整的热点聚合技能


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.