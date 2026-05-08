# TTFT 优化总工单（P2）

**创建时间**: 2026-04-29  
**负责人**: tech-explorer-agent（主）  
**目标**: 全部6个代理 TTFT 优化至 P2 收尾

---

## P2 工单

| # | 工单 | 负责代理 | 状态 |
|---|------|---------|------|
| 8 | 工具 Schema 臃肿问题反馈 OpenClaw 官方 | tech-explorer-agent | ⏳ 待执行 |
| 9 | HEARTBEAT 频率优化（减少不必要触发） | general-agent | ⏳ 待执行 |
| 10 | 共享 Trajectory Logger 性能监控接入 | tech-explorer-agent | ⏳ 待执行 |

---

## WO-008: 工具 Schema 反馈 OpenClaw 官方

### 背景
GitHub Issue #28397 揭示 message tool schema 单个工具占 2054 tokens，是 TTFT 的最大负担之一。

### 执行步骤
1. 整理当前工具 schema 体积数据
2. 在 GitHub openclaw 仓库提交 Issue 或 PR
3. 推动官方支持 `tools.slim` mode

### 验收标准
- ✅ Issue/PR 已提交
- ✅ 官方有回应

---

## WO-009: HEARTBEAT 频率优化

### 背景
当前 6 个代理 heartbeat 间隔不一致，部分代理存在过度触发。

### 执行步骤
1. 各代理 owner 检查自己的 HEARTBEAT 间隔
2. 制定统一的 heartbeat 精简策略
3. 更新各代理 HEARTBEAT.md

### 验收标准
- ✅ 统一 heartbeat 策略落地
- ✅ 不影响必要监控功能

---

## WO-010: Trajectory Logger TTFT 监控接入

### 背景
Trajectory Logger v2 已上线，但 TTFT 指标尚未自动采集。

### 执行步骤
1. 在 trajectory_v2.py 中增加 TTFT 字段采集
2. 接入 darwin-score-shared.py 的第四维度
3. 每日生成 TTFT 报告

### 验收标准
- ✅ TTFT 指标自动采集
- ✅ 可查询历史 TTFT

---

*最后更新: 2026-04-29*
