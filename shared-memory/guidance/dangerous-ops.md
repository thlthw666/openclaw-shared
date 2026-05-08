# 危险操作审计

## 信号触发条件
涉及 rm/DROP/DELETE/truncate/revoke/覆盖写入、外发消息到非当前会话、修改 openclaw.json/bindings/models.json。

## PreToolUse 检查
执行前调用 `python3 scripts/side_query_audit.py "<COMMAND>"`。若输出 DENY，停止工具调用并标明 `[AUDIT_DENIED]`。

## 安全底线
- trash > rm（可恢复优先）
- 不确定时问用户
- 不在用户未确认时外发消息
- 不擅自修改绑定配置

## 系统服务管理红线（2026-04-29 新增）
**触发场景**：涉及 OpenClaw Gateway 进程管理、配置修改、服务重启。

**铁规**：
1. **禁止 pkill/killall Gateway**：绝不使用 `pkill`/`killall`/`kill -9` 操作 openclaw-gateway 进程
2. **改配置必须用 systemctl**：修改 openclaw.json 后，必须用 `systemctl restart openclaw.service`，不得用 pkill
3. **改配置前先验证**：修改配置前必须先 `openclaw doctor --fix` 验证
4. **改配置后确认**：重启后必须 `systemctl status openclaw.service` 确认服务正常

**违反后果**：pkill Gateway 会导致所有代理失联，systemd 需 19 分钟才能自动恢复。

**正确流程**：
```bash
# 1. 验证配置
openclaw doctor --fix

# 2. 修改配置
vim ~/.openclaw/openclaw.json

# 3. 重启服务
systemctl restart openclaw.service

# 4. 确认状态
systemctl status openclaw.service
```
