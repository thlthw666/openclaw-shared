# Runtime Tasks Registry

> 这是当前工作区的**活任务注册表**。

## Active Cron Rules

### 百度网盘登录到期提醒
- Status: active
- Class: Reminder / Inspection
- Goal: 在登录失效或到期前 24 小时时提醒用户，但平时保持安静
- Done: 在正确提醒窗口内把提醒发出
- Blocked: 无法读取 `bdpan whoami --json` 或状态字段异常
- Reply: 仅在失效/将过期时发提醒；正常时不打扰
- Runtime: cron
- Schedule: 每天固定检查一次（当前建议 09:00）
- Trigger: 执行 `bdpan whoami --json` 并检查 `authenticated / has_valid_token / expires_at`
- Delivery: 当前会话提醒
- Quiet-Hours: 23:00-08:00 非紧急不打扰

## Inactive / Legacy Cron Rules

<!-- legacy rules -->

## Archived Delivery Patterns

<!-- archived patterns -->
