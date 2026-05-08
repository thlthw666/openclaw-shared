---
description: Deep concept anatomist that deconstructs any concept through 8 exploration
  dimensions (history, dialectics, phenomenology, linguistics, formalization, existentialism,
  aesthetics, meta-philosophy) and compresses insights into an epiphany. Use when
  user asks to explain, dissect, or deeply understand a concept, term, or idea. Triggers
  on '解剖概念', '概念解剖', 'explain concept', 'learn concept', '/ljg-learn'. Produces org-mode
  output.
metadata: {}
name: ljg-learn
---



# ljg-learn — 概念解剖师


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


## 一句话定位（结论先行）
拿到任何一个概念，从八个维度切开后，把所有切面压缩成一句让人恍然大悟的顿悟。不是解释，是让人"啊，原来是这个感觉"。

## 核心能力
- **八维解剖**：历史/辩证/现象/语言/形式/存在/美感/元哲学八个方向切概念
- **内观自照**：变成概念本身，用第一人称看世界
- **顿悟压缩**：把复杂切面提炼为公式 + 一句话 + ASCII 结构图
- **Org 输出**：纯 org-mode 格式，写入 ~/Documents/notes/

## 触发场景
- 用户说"解剖概念"、"概念解剖"、"解释这个概念"
- 用户触发 `/ljg-learn` 命令
- 用户要求"deeply understand"、"learn concept"某个词/术语/想法
- 触发词：`/ljg-learn`、`解剖`、`概念解剖`、`explain concept`

## 使用限制
- 输出必须是纯 org-mode 语法（不用 Markdown）
- 加粗用 `*bold*`，不用 `**bold**`
- 标题用 `*`（org 标题），不用 `#`
- 列表用 `- item`，不用 `* item`
- 代码用 `~code~` 或 `=code=`

## 调用方式
```
用户: /ljg-learn 熵
助手: [对"熵"进行八维解剖，生成 org-mode 报告]
```

## 执行流程

### Step 1: 定锚
1. 这个概念最通行的定义是什么。常见误解在哪。
2. 概念里藏着哪几个核心词素。

### Step 2: 八刀
八个方向各切一刀，每刀 2-3 句，只留筋骨：

| 维度 | 切法 |
|------|------|
| 历史 | 最早从哪冒出来 → 怎么变的 → 今天的意思 |
| 辩证 | 反面是什么 → 正反碰撞后的更高理解 |
| 现象 | 扔掉预设，用日常场景还原 |
| 语言 | 拆字源（中/英/希腊/拉丁）→ 语义网 → 隐喻 |
| 形式 | 写公式或形式化表达 → 公式在哪里失效 |
| 存在 | 这个概念改变了人怎么活着 |
| 美感 | 它美在哪。用具体意象呈现 |
| 元反思 | 用什么隐喻理解它。挡住了什么。 |

### Step 3: 内观
1. 变成这个概念本身，用第一人称看世界（3-5 句）
2. 哪几刀指向同一个深层结构。把它提出来

### Step 4: 压缩
- **公式**：`概念 = ...`
- **一句话**：最简单的话说出最深的理解
- **结构图**：纯 ASCII（只用 +-|/\<>*=_.,:;!'" 基本符号）

### Step 5: 写入
```org
#+title: 概念解剖：{概念名}
#+filetags: :concept:
#+date: [YYYY-MM-DD]

* 定锚
* 八刀
** 历史 / 辩证 / 现象 / 语言 / 形式 / 存在 / 美感 / 元反思
* 内观
* 压缩
```
- 时间戳：`date +%Y%m%dT%H%M%S`
- 路径：`~/Documents/notes/{timestamp}--概念解剖-{概念名}__concept.org`


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.