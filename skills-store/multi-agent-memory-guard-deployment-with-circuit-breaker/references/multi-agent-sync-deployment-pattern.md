# 多代理同步部署模式参考

## 场景

需要为多个 AI 代理同步部署相同的配置、脚本或防护机制时使用。

## 标准流程

### 1. 检查现有代理列表

```bash
ls -d ~/.kimi/agents/*/
```

### 2. 批量部署脚本

```bash
for agent in trend stock-analyst writer cognitive tech-explorer; do
    mkdir -p ~/.kimi/agents/$agent/scripts
    cp ~/kimi-free-api/scripts/startup_memory_guard.sh ~/.kimi/agents/$agent/scripts/
    cp ~/kimi-free-api/scripts/safe_memory_search.sh ~/.kimi/agents/$agent/scripts/
    chmod +x ~/.kimi/agents/$agent/scripts/*.sh
done
```

### 3. 批量更新配置文件

对于需要修改 AGENTS.md 的情况：

```bash
for agent in trend stock-analyst writer cognitive tech-explorer; do
    # 方法1：使用 sed 在特定位置插入内容
    sed -i '/## Every Session/a \
\
1. **记忆防护检查（强制执行）**\
   ```bash\
   bash ~/.kimi/agents/'$agent'/scripts/startup_memory_guard.sh\
   ```' ~/.kimi/agents/$agent/AGENTS.md
    
    # 方法2：使用编辑工具逐个修改（更安全）
    # 手动编辑每个代理的 AGENTS.md
done
```

### 4. 创建共享协议文档

在项目根目录创建共享协议文档，记录：
- 防护机制说明
- 阈值配置
- 适用代理列表
- 更新历史

示例：`six-agents-memory-guard-protocol.md`

### 5. 验证部署结果

```bash
# 检查脚本是否存在
for agent in trend stock-analyst writer cognitive tech-explorer; do
    echo "=== $agent ==="
    ls -la ~/.kimi/agents/$agent/scripts/
done

# 检查 AGENTS.md 是否更新
for agent in trend stock-analyst writer cognitive tech-explorer; do
    echo "=== $agent ==="
    grep -A 5 "Every Session" ~/.kimi/agents/$agent/AGENTS.md
done
```

### 6. 重启 Gateway 使配置生效

```bash
openclaw doctor --restart

# 验证重启成功
ps aux | grep openclaw
```

## 最佳实践

### 脚本部署

1. **使用相对路径**：在 AGENTS.md 中引用脚本时，使用代理特定的路径
   ```bash
   bash ~/.kimi/agents/$AGENT_NAME/scripts/startup_memory_guard.sh
   ```

2. **设置可执行权限**：部署后立即设置 `chmod +x`

3. **保留备份**：批量修改前备份原始配置
   ```bash
   for agent in trend stock-analyst writer cognitive tech-explorer; do
       cp ~/.kimi/agents/$agent/AGENTS.md ~/.kimi/agents/$agent/AGENTS.md.backup
   done
   ```

### 配置同步

1. **使用共享协议文档**：避免配置漂移
2. **版本控制**：记录每次更新的时间和原因
3. **渐进式部署**：先在一个代理上验证，再推广到其他代理

### 验证策略

1. **启动验证**：重启后检查每个代理是否正常启动
2. **功能验证**：测试防护机制是否实际生效
3. **日志验证**：检查是否有执行日志

## 常见问题

### 问题1：脚本路径不一致

**症状**：某些代理找不到脚本

**原因**：使用了绝对路径或硬编码的代理名称

**解决**：使用代理特定的路径或环境变量

### 问题2：配置未生效

**症状**：重启后防护机制未启动

**原因**：AGENTS.md 更新位置错误或格式不正确

**解决**：确保更新在 "Every Session" 部分，使用正确的 markdown 格式

### 问题3：部分代理失败

**症状**：某些代理部署成功，某些失败

**原因**：代理目录结构不一致或权限问题

**解决**：逐个检查失败代理的目录结构和权限

## 回滚流程

如果部署出现问题，快速回滚：

```bash
# 恢复备份
for agent in trend stock-analyst writer cognitive tech-explorer; do
    cp ~/.kimi/agents/$agent/AGENTS.md.backup ~/.kimi/agents/$agent/AGENTS.md
done

# 删除部署的脚本
for agent in trend stock-analyst writer cognitive tech-explorer; do
    rm -rf ~/.kimi/agents/$agent/scripts/
done

# 重启 Gateway
openclaw doctor --restart
```