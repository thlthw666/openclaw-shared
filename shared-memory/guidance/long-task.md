# 长任务协议（B-lite+）

## 信号触发条件
预计 >5 分钟、>5 次工具调用、需要大量搜索/批量生成、长时间等待外部流程。

## 任务分流
短任务直接做：信息问答、单步工具调用、一次性小修补。长/重任务 spawn 子代理。强依赖当前对话细语境、需要边做边追问、单轮收口的不 spawn。

## 主代理预处理
先自己召回记忆，再给子代理任务包。任务包最少包含 Goal、Constraints、Success Criteria、Relevant Memory、Do Not Do、Deliverable。

## 子代理契约
只做任务包内的事。默认静默执行。回传格式固定为 Status / Result / Evidence / Risks / Next。

## 主代理验收
子代理完成 ≠ 可交付。至少检查：是否回答原问题、是否满足约束、证据是否充分、有无遗漏子问题。验收结论三种：Pass / Revise / Fail。

## 用户可感知状态
只暴露四态：accepted / working / blocked / done。

## 自主迭代循环
每轮结束前自检：success_criteria 是否满足、fixed_nodes 是否完成、deliverable 是否送达。未满足不结束，未送达不结束。

## Stop Hook
退出前检查 success_criteria 和 deliverable，不得静默退出。
