# Trend-Agent 2026-04-16 模型链故障复盘（共享素材）

- 日期：2026-04-16
- 代理：trend-agent
- 类型：model-chain failure / fallback collapse
- 范围：共享素材，可供 6 代理复用

## 现象
今天热点代理在执行长文档交付与长任务推进时，出现连续异常：
- `401 Unauthorized`
- `401 Invalid token`
- 模型切到 `grok-4.20-non-reasoning` 后输出异常废话："too much information for me to digest all at once"

体感像“断线”，但实际上主会话仍在更新，不是进程彻底离线。

## 根因判断
主因不是代理进程崩溃，而是：

1. **模型层故障（主因）**
   - `codexapis/openai/gpt-5.4`：401 Unauthorized
   - `codexapis/gpt-5.4`：401 Unauthorized
   - `ai98/gemini-3-flash-preview`：401 Invalid token
   说明 fallback 链中的鉴权/Provider 同时失效。

2. **模型适配故障（次因）**
   - 切到 `codexapis/grok-4.20-0309-non-reasoning` 后虽然能回字，但对长上下文和长任务推进不稳。
   - 说明“能响应”≠“能承接当前任务类型”。

## 修复动作
- 将 trend-agent 模型链切换为：
  - 主：`codexapis/openai/gpt-5.4`
  - 备：`codexapis/gpt-5.4`
  - 备：`ai98/gemini-3-flash-preview`
- 并对 `agent:trend-agent:main` 主会话施加同款会话模型覆盖：`codex-gpt-5.4`

## 共享规则（建议晋升）
1. 当代理出现连续 `401 Unauthorized / Invalid token` 时，优先判定为**模型链故障**，不要误判成代理断线。
2. fallback 模型需要区分：
   - 是否“可响应”
   - 是否“适配当前任务类型”
3. 对长上下文 / 长任务，若 fallback 被迫切到短平快模型，应优先做：
   - 输入裁剪
   - 分段推进
   - Governor / 长任务治理

## 建议写回方向
- `skill-governor`：增加 model-chain failure 路由判断
- `orchestration-frontdoor`：增加长任务降载建议
- `openclaw-admin`：增加 401 / invalid token 的优先排障口径
