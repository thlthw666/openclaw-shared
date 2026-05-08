# Routing Rules

## Meta-Gate 默认规则

### autonomous
满足多数条件：
- 单一 skill 即可完成
- 无删除 / 覆盖 / 配置修改 / 外发
- 无复杂交付
- 无多步验收

### algorithmic
命中任一：
- 预计多个 skill
- 需要深度分析
- 需要结构化文档交付
- 路径不唯一
- 需要多步验证

### guarded
命中任一：
- 删除 / 覆盖 / 批量修改
- 配置、模型、bindings 变更
- 对外发送到非当前会话
- 高风险系统写操作

## 设计原则

- 简单任务默认快跑
- 复杂任务先过脑子
- 高风险任务必须 guarded
- 学习先进入 Governor 数据层，不直接污染 brain
