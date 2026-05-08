# Shared Root Contract Candidate: Governor × Long-Task v1

## Shared Root 应持有的统一契约
1. JobSpec schema
2. Workorder state machine
3. Acceptance contract
4. Task truth mapping contract

## Why shared root
- 避免 Governor workspace 与 Long-Task shared core 各自长出一份近似但不完全一致的协议
- 避免未来 6 代理在不同 workspace 漂移

## Candidate Scope
### Own in shared root
- schema 定义
- state semantic 定义
- acceptance semantic 定义
- truth mapping semantic 定义

### Keep in workspace
- 当前代理的具体 master task 文件
- 当前代理 delivery 习惯
- 当前代理 runtime state

## Upgrade Rule
- Governor 侧的 JobSpec / acceptance 规范，下一步应迁入 shared root
- Long-Task 侧 adapter 只保留 wrapper / compatibility path
