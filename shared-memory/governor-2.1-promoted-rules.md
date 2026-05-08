# Governor 2.1 Key Rules Promotion

## 应晋升到共享执行基线的规则

### 1. 总工单未完成，不得用阶段总结冒充结束
- 适用：所有 Governor 驱动长任务
- 原因：避免“说继续推进，实际停了”

### 2. 多代理灰度必须双证据验收
- 至少需要：
  - register shape 已更新
  - 新 agent 已出现 live tool event

### 3. 指标必须分三层看
- token plane
- execution plane
- stability plane

### 4. 模型链 / fallback / delivery 必须进入 fault taxonomy
- model_chain_fault
- fallback_chain_failure
- delivery_fault

### 5. Gateway reload / plugin 生效验证优先走 gateway-management 口径
- 先认监听进程
- 再判 managed / unmanaged
- 最后看 live evidence
