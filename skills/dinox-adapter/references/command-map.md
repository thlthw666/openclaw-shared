---
description: Dinox 常见用户意图到 CLI 读写命令的映射表，优先给出稳定的只读探针与回退路径。
---

# Dinox Command Map

## 1. 命令面快照 / 能力盘点

- 意图：先看 Dinox 现在到底支持什么
- 首选：`python3 /root/.openclaw/skills/dinox-cli/scripts/list_commands.py`
- 机器可读：`python3 /root/.openclaw/skills/dinox-cli/scripts/list_commands.py --json`
- 回退：`dino schema --offline`
- 示例提问：
  - “Dinox 现在有哪些可用命令？”
  - “先给我一份 Dinox CLI 的全量命令快照。”

## 2. 粗查笔记（Read）

- 意图：先用关键词找候选笔记
- 首选：`dino note search "<关键词>" --limit 5 --offset 0 --format json --offline`
- 回退：`dino ask "<问题>"`（远端失败会自动回退本地）
- 说明：`--offset 0` 目前是稳定调用约束，别省。
- 示例提问：
  - “查一下 Dinox 里有没有 QMT 相关笔记。”
  - “帮我搜 Dinox 里关于学习时报的记录。”

## 3. 细读笔记（Read）

- 意图：已经知道 note id，要看正文或预览
- 首选预览：`dino note preview <id> --lines 40 --format json --offline`
- 首选详情：`dino note detail <id> --format json --offline`
- 回退：先 `note search`，再 `note detail`
- 示例提问：
  - “把这条笔记展开给我看。”
  - “先给我前 40 行预览。”

## 4. 图谱统计（Read）

- 意图：先看 Dinox 图谱规模和连通情况
- 首选：`dino graph stats --format json --offline`
- 回退：`dino meta stats --format json --offline`
- 示例提问：
  - “Dinox 图谱现在多大？”
  - “孤立笔记有多少？”

## 5. 相关图谱 / 关系查询（Read）

- 意图：围绕某条笔记看关系网络
- 首选：`dino graph related <id> --depth 2 --format json --offline`
- 回退：`dino graph backlinks <id> --format json --offline`
- 示例提问：
  - “这条笔记还关联了哪些笔记？”
  - “给我看它二度关系里的相关笔记。”

## 6. 元信息统计（Read）

- 意图：看 notes/tags/boxes 等总体规模
- 首选：`dino meta stats --format json --offline`
- 回退：`dino info --format json`
- 示例提问：
  - “Dinox 里现在总共有多少笔记/标签/盒子？”

## 7. 写操作（Write）

- 意图：新增/修改 note、todo、tag、box、prompt
- 首选：先说明对象 + 动作，再执行底层命令
- 常见命令：
  - `dino note create ...`
  - `dino note update ...`
  - `dino todo update ...`
  - `dino tag add ...`
  - `dino box add ...`
- 规则：必须先确认，不允许静默执行

## 8. 管理操作（Admin）

- 意图：改配置、改存储、重启 daemon、升级 CLI
- 常见命令：
  - `dino config set ...`
  - `dino storage upload ...`
  - `dino daemon ...`
  - `dino update`
- 规则：必须先解释影响面，再确认
