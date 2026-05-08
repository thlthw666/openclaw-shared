---
name: apple
description: Apple/macOS 专用技能集合，包含 iMessage、Reminders、Notes、FindMy 等 macOS 自动化功能。仅在 macOS 系统上加载
metadata:
  platform: macOS
  requires:
    os: darwin
---

# apple

Apple/macOS 专用技能集合。这些技能仅在 macOS 系统上可用。

## 子技能

### 1. apple-notes
管理 Apple Notes（备忘录）。

### 2. apple-reminders
管理 Apple Reminders（提醒事项）。

### 3. findmy
使用 FindMy 定位设备。

### 4. imessage
发送和接收 iMessage 消息。

## 使用方式

每个子技能都有独立的 SKILL.md，请直接访问对应子目录：
- `apple-notes/SKILL.md`
- `apple-reminders/SKILL.md`
- `findmy/SKILL.md`
- `imessage/SKILL.md`

## 平台限制

⚠️ **仅限 macOS**：这些技能依赖 macOS 系统 API，在 Linux/Windows 上不可用。

## Out of Scope

本技能**不适用**于以下场景：
- 非 macOS 系统
- 跨平台自动化（使用通用工具）
- 需要 iOS 设备的功能

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.