# Governor × Long-Task Shared Baseline

## 共享结论
- Governor 主治理，不吞并 Long-Task
- Long-Task 主执行，不重复定义治理语义
- Shared Protocol 层统一：JobSpec / state / acceptance / task truth mapping

## 禁止事项
- 双写 task truth
- Long-Task 自造第二套 task schema
- visible done 冒充 accepted done

## 推荐默认模式
- >3 步任务：Governor 判定 + 生成 JobSpec
- Long-Task 编排执行
- Governor acceptance 决定最终 done
