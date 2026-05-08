# Governor 2.2 Shared Baseline

## 新增共享能力
1. JobSpec v1 统一结构
2. Auto-Advance 原型
3. Acceptance Runner 原型
4. Runtime Event -> Workorder Status Bridge v1
5. >3 步任务默认总工单模板

## 共享执行原则
- 超过 3 步默认生成总工单
- 每个子项完成必须写 ledger
- runtime event 可以改变工单状态
- acceptance 不再只是结尾动作，而是执行内核一部分

## 共享目的
把 Governor 从“方法论”升级成“可执行内核雏形”。
