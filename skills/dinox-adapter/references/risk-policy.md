---
description: Dinox 操作的风险分层策略，区分 read、write、admin 并规定确认门槛。
---

# Dinox Risk Policy

## Read tier

定义：纯读取，不改 Dinox 状态。

典型命令：
- `dino schema --offline`
- `dino note search "关键词" --limit 5 --offset 0 --format json --offline`
- `dino note preview <id> --lines 40 --format json --offline`
- `dino note detail <id> --format json --offline`
- `dino graph stats --format json --offline`
- `dino meta stats --format json --offline`

策略：
- 可直接执行
- 默认先粗查再细读
- 输出必须说明你查了什么、命中了什么、下一步建议看哪条

## Write tier

定义：会新增、修改、软删除业务对象。

典型命令：
- `dino note create ...`
- `dino note update ...`
- `dino note delete ...`
- `dino todo create ...`
- `dino todo update ...`
- `dino tag add ...`
- `dino box add ...`
- `dino prompt add ...`

策略：
- 必须先确认
- 执行前必须复述：对象、动作、影响范围
- 若一次改多个对象，必须列清单

写操作确认模板：
- “我将对 Dinox 执行以下操作：创建 1 条笔记《XXX》。”
- “我将把 note `<id>` 的标签更新为 `[A, B]`。”
- “我将给 note `<id>` 追加 3 个 todo 项。”

## Admin tier

定义：会影响配置、存储、后台进程或 CLI 版本。

典型命令：
- `dino config set ...`
- `dino storage test ...`
- `dino storage upload ...`
- `dino daemon restart`
- `dino update`

策略：
- 一律先解释影响面
- 一律要求明确确认
- 涉及路径、桶、provider、重启行为时，必须点名目标对象

管理操作确认模板：
- “我将修改 Dinox 配置项 `<key>` 为 `<value>`。”
- “我将把本地文件 `<path>` 上传到 `<bucket/prefix>`。”
- “我将重启 Dinox daemon，这会中断当前 CLI 后台进程。”

## Unknown tier

定义：命令不在快照里，或 schema / 文档没有覆盖。

策略：
1. 先跑 `list_commands.py` 或 `dino schema --offline`
2. 仍无法确认时，不执行写/管理动作
3. 先把未知点告诉用户，再补调查
