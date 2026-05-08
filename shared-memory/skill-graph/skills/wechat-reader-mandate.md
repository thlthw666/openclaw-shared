---
title: wechat-reader-mandate
description: 微信文章必须用 wechat-reader 技能读取
version: v0.1.0
tags: [auto-generated, wechat]
agent: [all]
created: 2026-04-30
---

# 技能卡片：wechat-reader-mandate

## 触发条件
- URL 包含 mp.weixin.qq.com

## 行为规范
- 必须使用 wechat-reader 技能链
- 禁止使用 web_fetch 或 browser 作为第一选择
- 失败后按 fallback 顺序重试
