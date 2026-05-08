# 常用命令速查

## 记忆操作
```bash
# 搜索记忆
memory_search "关键词"

# 获取完整记忆
memory_get --chunkId "xxx"

# 查看记忆上下文
memory_timeline --chunkId "xxx"

# 写入共享记忆
memory_write_public --content "内容"
```

## 子代理管理
```bash
# 列出子代理
subagents list

# 终止子代理
subagents kill --target "label"

# Spawn 子代理（隔离模式）
sessions_spawn --task "任务" --mode run

# Spawn 子代理（继承上下文）
sessions_spawn --task "任务" --context fork
```

## Skill 操作
```bash
# 搜索 Skill
skill_search "意图"

# 获取 Skill 详情
skill_get --skillId "xxx"

# 安装 Skill
skill_install --skillId "xxx"

# 发布 Skill（本地共享）
skill_publish --skillId "xxx" --target agents

# 发布 Skill（Hub）
skill_publish --skillId "xxx" --target hub --visibility public
```

## 系统操作
```bash
# 检查系统状态
openclaw status

# 验证配置
openclaw doctor --fix

# 重启 Gateway
systemctl restart openclaw.service

# 查看服务状态
systemctl status openclaw.service

# 查看日志
journalctl -u openclaw.service -f
```

## 文件操作
```bash
# 读取文件
read --path "路径"

# 写入文件
write --path "路径" --content "内容"

# 编辑文件
edit --path "路径" --edits '[{"oldText":"旧","newText":"新"}]'
```

## 上下文管理
```bash
# 查看会话状态
session_status

# 主动 Flush（上下文 >70%）
# 自动触发，无需手动调用
```

---
_本文档由 Token 优化方案生成，目标：快速查找常用命令_
