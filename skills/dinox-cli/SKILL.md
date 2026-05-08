---
name: dinox-cli
description: Use when managing Dinox through one CLI surface: auth/login, sync, notes, todos, tags, boxes, prompts, MCP, storage, graph, meta, config, schema, or asking questions against the Dinox knowledge base. Prefer this over older Dinox wrapper skills when you want a single maintained low-level execution entrypoint.
metadata:
  clawdbot:
    emoji: 📝
    requires:
      commands:
        - python3
        - dino
---

# Dinox CLI

这是 **Dinox 的底层执行层**。

它负责两件事：
- 把代理需要的 Dinox 动作，稳定地转发给上游 `@dinoxx/dinox-cli`
- 给上层 skill/adapter 提供统一入口（尤其是 `schema`、`ask`、只读查询）

如果任务需要“意图识别 / 风险分级 / 先粗查再细读 / 写操作确认”，那一层属于 **`dinox-adapter`**，不放在这里。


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


## 统一入口

优先使用：

```bash
dino ...
```

若本机没有 `/usr/local/bin/dino`，则使用：

```bash
python3 /root/.openclaw/skills/dinox-cli/scripts/dino.py ...
```

## 支持的底层模块

- `auth`：登录、登出、状态检查
- `sync`：同步本地缓存
- `schema`：导出 Dinox 命令面
- `info`：查看 CLI 版本与技能目录
- `config`：读取/写入 Dinox 配置
- `storage`：查看/测试/上传对象存储
- `tag` / `box` / `prompt`：标签、盒子、提示词管理
- `note`：搜索、读取、预览、详情、创建、更新、删除、星标
- `graph`：反链、出链、相关图谱、图谱统计
- `meta`：全局统计与元信息
- `todo`：待办项搜索与更新
- `mcp` / `daemon` / `update`：MCP、后台进程、CLI 更新
- `ask`：本 wrapper 额外补的一层问答入口

## Ask 行为

`dino ask` 的顺序：
1. 先请求远端 `/api/openapi/askai`
2. 远端 ask 失败时，自动回退到本地 note search

这样即使远端问答抖动，命令仍可用。

## 读层稳定性说明

当前上游 `note search` 在未显式传 `--offset` 时，可能报：

```text
--offset must be a non-negative integer
```

这个 wrapper 已对 `dino note search ...` 自动补 `--offset 0`，避免代理在只读检索路径上踩坑。

如果你在别处手写底层命令，也建议显式写上：

```bash
dino note search "关键词" --limit 5 --offset 0 --format json --offline
```

## 命令面快照

可用下面的 helper 导出当前 CLI 的全量命令快照：

```bash
python3 /root/.openclaw/skills/dinox-cli/scripts/list_commands.py
python3 /root/.openclaw/skills/dinox-cli/scripts/list_commands.py --json
```

这个快照适合：
- 给代理看当前 Dinox 到底支持哪些命令
- 给 `dinox-adapter` 生成/校对命令映射
- 做升级前后的命令面 diff

## 示例

```bash
dino auth status --offline
dino info --format json
dino schema --offline
dino config get --format json
dino storage list --format json --offline
dino note search "QMT" --limit 3 --offset 0 --format json --offline
dino graph stats --format json --offline
dino meta stats --format json --offline
dino ask "我有哪些关于学习时报的笔记。"
```

## 一次性迁移：从 `dinoxai-notes` 迁过来

```bash
python3 /root/.openclaw/skills/dinox-cli/scripts/migrate_auth.py
```

它会把旧 token 迁到新的 `~/.config/dinox/config.json`。

## 正式库写入强制规范（2026-04-13 固化）

向正式共享知识库（六代理共享知识库）写入笔记时，必须严格遵守以下规范：

### 强制规则

1. **CLI 参数统一**：`--boxes`（复数）作为唯一标准写法，禁止使用 `--box` 或 `--zettel_boxes`
2. **正式库禁入内容**：以下类型的内容禁止写入正式库，只能先放待审区：
   - TEST / TMP / smoke test 记录
   - 阶段汇报、日报快照等非最终产物
   - stub / 占位 / 未完成的半成品条目
3. **写后验收**：每次 `dino note create` 成功后，必须执行 `dino note detail <note_id>` 回读验收，确认内容完整

### 准入判断

以下类型才允许直接进入正式库：
- 深度研究报告 / 市场 / 行业分析结论
- 长期有效的工具手册 / SOP
- 微信 / 网页文章精华提取后的结构化知识卡
- 人物 / 信息源图谱
- 认知分析、拓扑研究等长期价值内容

以下类型必须先进待审区：
- 经验总结、方法论提炼
- 跨代理需要复用的共识规则

### 失效条件

若 Dinox 官方 CLI 路径或参数规范发生变化，以官方文档为准，本规范自动失效。


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.