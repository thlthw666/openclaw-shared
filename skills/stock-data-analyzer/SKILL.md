---
description: 'A股实时股票数据分析工具，支持多数据源行情抓取、热门股票查看与简单监控。适用于用户要求查看 A 股实时行情、批量报价或命令行监控时。


  触发场景：用户询问股票分析、市场数据、技术指标时


  关键词：stock、data、analyzer'
metadata:
  requires:
    commands:
    - python3
    - bash
name: stock-data-analyzer
---



# Stock Data Analyzer

提供一个轻量的 A 股实时数据工具，适合快速看盘和命令行监控。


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


## 功能
- 获取单只或多只 A 股实时行情
- 支持多数据源（如新浪、东方财富、腾讯）
- 支持热门股票查看
- 支持简单监控模式

## 使用方式
```bash
python3 stock-tools.py 000001 600519
python3 stock-tools.py watch 000001 600519
```

## 说明
- 股票代码支持常见 A 股代码格式，如 `000001`、`300059`、`600519`
- 若环境未安装依赖，可先执行 `bash install.sh`

## 附加说明
- `install.sh` 会安装 Python 依赖并创建 `stocks` / `stock-watch` 快捷命令
- 数据源可能受外部服务可用性影响


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.