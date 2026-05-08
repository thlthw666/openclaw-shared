---
title: 错误模式
description: 常见错误模式与解决方案，包括 wechat-reader 失败、delivery 失败等
tags: [error, pattern, troubleshooting]
agent: [all]
---

# 错误模式

## 常见错误

### 1. 微信文章读取失败

**原因**：验证码拦截

**解决**：
1. 切换到 Python Fallback → [[wechat-reader-rules]]
2. 记录到 status.md
3. 如果持续失败，更新规则

### 2. 资产优先级违反

**原因**：没有先查 Skill

**解决**：
1. 立即停止
2. 查 [[asset-priority-rules]]
3. 记录到 Growth-Log.md

### 3. 投递失败

**原因**：消息发送失败

**解决**：
1. 检查 Feishu 连接
2. 写本地文件作为兜底
3. heartbeat 重试

## 错误记录格式

```markdown
## YYYY-MM-DD HH:MM
- 错误类型：
- 任务描述：
- 原因分析：
- 解决方案：
- 防止措施：
```

## 相关链接

- 规则：[[evolution-rules|演化规则]]
- 记忆：[[memory-system|记忆系统]]

---

*持续积累，形成 SOP*
