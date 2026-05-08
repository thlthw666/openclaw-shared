# 六代理共享规则 - 技能图谱同步协议

**生效时间**: 2026-05-01
**适用范围**: 所有六代理 (general-agent, trend-agent, stock-analyst-agent, writer-agent, cognitive-agent, tech-explorer-agent)

---

## 🎯 核心规则

### 技能变动必须同步更新技能图谱

**触发条件** (任一命中即触发):
1. 安装新技能 (`openclaw skills install`)
2. 删除技能 (`rm -rf skills/xxx`)
3. 更新技能内容 (修改 `SKILL.md`)
4. 技能重命名/移动

**自动同步机制**:
- OpenClaw 会在下次启动时自动重建技能图谱
- 技能图谱由 OpenClaw 内部维护，无需手动执行脚本
- 技能变动后，建议重启 Gateway 以立即生效：`systemctl restart openclaw.service`
- **新增**: 同步更新 Capability Index（能力索引）

**Capability Index 同步**:
```bash
# 技能变动后，同步更新能力索引
python3 /root/.openclaw/shared-memory/scripts/sync_capability_index.py
```

**验证标准**:
- 技能图谱中的技能列表与实际文件系统一致
- 所有技能都有有效的元数据 (name + description)
- 可用 `openclaw skills check` 验证技能依赖
- **新增**: Capability Index 包含所有六代理的最新技能列表

---

## 📋 执行检查表

每次技能变动后,建议完成以下检查:

- [ ] 重启 Gateway (可选，立即生效): `systemctl restart openclaw.service`
- [ ] 验证技能依赖: `openclaw skills check`
- [ ] 记录变动到 `memory/YYYY-MM-DD.md`

---

## ⚠️ 违反后果

**不同步技能图谱的后果**:
1. 技能路由失效 (skill-router.json 过时)
2. 技能依赖检查失败
3. 技能审计报告不准确
4. 其他代理无法发现新技能

---

## 🔧 自动化建议

**理想状态**: 技能变动自动触发图谱更新

**当前可用方案**:
```bash
# 在 ~/.bashrc 或 ~/.zshrc 添加别名
alias skill-install='openclaw skills install "$@" && systemctl restart openclaw.service'
alias skill-remove='rm -rf "$@" && systemctl restart openclaw.service'
```

**注意**: 频繁重启会影响其他活跃代理，建议批量操作后统一重启

---

## 📊 技能图谱位置

**中心图谱**: `/root/.openclaw/shared-memory/skill-graph.json`

**各代理本地缓存**:
- general-agent: `workspace-general-agent/skill-graph-cache.json`
- trend-agent: `workspace-trend-agent/skill-graph-cache.json`
- stock-analyst-agent: `workspace-stock-analyst-agent/skill-graph-cache.json`
- writer-agent: `workspace-writer-agent/skill-graph-cache.json`
- cognitive-agent: `workspace-cognitive-agent/skill-graph-cache.json`
- tech-explorer-agent: `workspace-tech-explorer-agent/skill-graph-cache.json`

---

## 🎯 落地时间表

| 代理 | 状态 | 落地时间 |
|------|------|----------|
| general-agent | ✅ 已落地 | 2026-05-01 |
| trend-agent | 🔄 待落地 | 2026-05-01 |
| stock-analyst-agent | 🔄 待落地 | 2026-05-01 |
| writer-agent | 🔄 待落地 | 2026-05-01 |
| cognitive-agent | 🔄 待落地 | 2026-05-01 |
| tech-explorer-agent | 🔄 待落地 | 2026-05-01 |

---

**规则生效日期**: 2026-05-01
**下次审查日期**: 2026-06-01
