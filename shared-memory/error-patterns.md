# Error Patterns - 错误模式积累

> 本文件记录六代理运行中发现的错误模式，用于持续优化。
> 每个错误模式包含：问题描述、根因、解决方案、预防措施。

---

## 错误模式模板

```markdown
## [YYYY-MM-DD] 错误模式标题

**问题类型**：timeout | delivery_failed | model_error | skill_not_found | memory_truncated

**发生次数**：N次

**问题描述**：
- 发生了什么

**根因分析**：
- 为什么发生

**解决方案**：
- 如何解决

**预防措施**：
- 如何防止再犯

**相关代理**：
- agent-name

**最后更新**：YYYY-MM-DD
```

---

## 已记录的的错误模式

### 2026-04-30 微信文章读取失败

**问题类型**：skill_not_found

**问题描述**：
- wechat-reader 技能被安装但未使用
- 先用了 web_fetch 和 browser，浪费了3次尝试

**根因分析**：
- 没有先查技能库就动手
- 没有读 SKILL.md 了解正确用法

**解决方案**：
- 建立 URL 模式匹配规则：mp.weixin.qq.com → wechat-reader

**预防措施**：
- 遵守 Evolution-Rules.md 的资产优先原则

**相关代理**：general-agent

---
