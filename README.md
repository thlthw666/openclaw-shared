# OpenClaw 共享层备份

## 内容说明

- `skills/` - 共享技能库（安装的 Skills）
- `shared-memory/` - 六代理共享记忆层
- `scripts/` - 共享脚本
- `extensions/` - 扩展配置（不含运行时数据）
- `flows/` - Flow 配置
- `plugins/` - 插件配置
- `configs/` - OpenClaw 主配置
- `agents/` - 各代理核心配置（不含 session 历史）

## 完全恢复步骤

### 1. 恢复完整 OpenClaw 环境
```bash
# 克隆本仓库
git clone https://github.com/thlthw666/openclaw-shared.git ~/openclaw-shared

# 恢复到 ~/.openclaw/
rsync -a --exclude='*.jsonl' --exclude='sessions/' ~/openclaw-shared/skills/ ~/.openclaw/skills/
rsync -a ~/openclaw-shared/shared-memory/ ~/.openclaw/shared-memory/
rsync -a ~/openclaw-shared/scripts/ ~/.openclaw/scripts/
rsync -a ~/openclaw-shared/extensions/ ~/.openclaw/extensions/
rsync -a ~/openclaw-shared/flows/ ~/.openclaw/flows/
rsync -a ~/openclaw-shared/plugins/ ~/.openclaw/plugins/
cp ~/openclaw-shared/configs/openclaw.json ~/.openclaw/openclaw.json
```

### 2. 恢复代理配置
```bash
cp ~/openclaw-shared/agents/*/sessions.json ~/.openclaw/agents/*/sessions.json
cp ~/openclaw-shared/agents/main/agent/models.json ~/.openclaw/agents/main/agent/models.json
```

### 3. 重新安装 skills
```bash
openclaw skills install --all
```

### 4. 需要手动恢复（未包含）
- `~/.openclaw/memory/` - MemOS 本地记忆数据库
- `~/.openclaw/memos-local/` - MemOS 运行时数据
- `~/.openclaw/credentials/` - 凭据（手动配置）
- Session 历史日志

## 最近更新
2026-05-08
