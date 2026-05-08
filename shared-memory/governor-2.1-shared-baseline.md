# Governor 2.1 Shared Baseline

## 目的
把 Governor 2.0 的闭环成果升级成 2.1 可共享执行基线，供 6 代理复用。

## 共享结论
1. **Governor 总工单模式已验证可行**
   - 主工单 + 子工单 + ledger closeout + 自动打勾，能把长任务从“口头推进”变成“可恢复闭环”。

2. **多代理 pilot 灰度必须双证据验收**
   - 配置生效不算完成。
   - 至少需要：
     - register shape 已更新
     - 新 agent 已出现 live tool event

3. **Governor 指标必须分层看**
   - token plane
   - execution plane
   - stability plane
   - 不能只看 token 节省。

4. **模型链 / fallback / delivery 必须进入 fault taxonomy**
   - provider_balance_exhausted
   - provider_capacity_exhausted
   - provider_auth_failure
   - fallback_chain_failure
   - delivery_fault / doc_url missing / last mile failure

5. **双脑协同必须轻连接**
   - Governor 主内
   - Brain 主外
   - Governor 只产 candidate，不直写 Brain 正式层

## 共享执行纪律
- 长任务默认先建总工单，再滚动推进
- 未完成不得靠阶段总结冒充完成
- 所有完成态必须以 planned/verified/delivered=true 为准
- Gateway reload / plugin 生效验证优先走 gateway-management 口径

## 推荐共享文件
- `governor-2.1-acceptance-checklist.md`
- `2026-04-20-governor-control-plane-v1.md`
- `2026-04-20-governor-brain-interface-contract-v1.md`

## 适用范围
- tech-explorer-agent
- writer-agent
- stock-analyst-agent
- 后续可扩到其余代理
