# FIX Engine - 6代理共同进化机制

## 设计思想

参考 OpenSpace 的 FIX 机制：**失败不是终点，而是进化的触发器。**

当任意代理遇到失败（工具报错、用户纠正、重复踩坑），FIX Engine 自动：
1. 采集错误到共享错误库（`shared-errors.jsonl`）
2. 分析是否跨代理可复用
3. 生成修复建议并同步到对应代理的 Evolution-Rules 或 SKILL.md
4. 定期巡检，推动共同进化

## 文件结构

```
fix-engine/
  README.md              # 本文件
  shared-errors.jsonl    # 共享错误库（所有代理写入）
  fix-candidates.json    # 待处理的修复候选
  fix-history.jsonl      # 已处理的修复记录
  fix_engine.py          # 核心引擎脚本
```

## 触发方式

1. **实时触发**：任意代理发现错误时，调用 `fix_engine.py report`
2. **定时触发**：每日 03:00 cron 运行 `fix_engine.py analyze`，生成修复建议
3. **手动触发**：`fix_engine.py fix <error_id>` 立即修复

## 错误等级

- `P0`：影响用户交付的严重错误，立即处理
- `P1`：重复出现（≥2次）的问题，本周内修复
- `P2`：单次偶发，记录观察

## 共同进化路径

```
代理遇到失败
  → fix_engine.py report (写入 shared-errors.jsonl)
  → 自动分析：是否跨代理? 是否重复?
  → 生成修复建议 (fix-candidates.json)
  → 写入对应代理 Evolution-Rules.md 或 shared-memory/agent-runtime-rules-v2.md
  → 所有代理下次启动时自动读取新规则
  → 进化完成
```

## 各代理集成方式

### 上报错误（任意代理可调用）
```bash
python3 /root/.openclaw/shared-memory/fix-engine/fix_engine.py report <agent_name> <error_type> "错误描述"
```

### 错误类型速查
| error_type | 场景 |
|---|---|
| auth_error | OAuth/鉴权失败 |
| session_corrupt | 400/transcript 污染 |
| model_error | 模型调用失败 |
| delivery_failed | 飞书消息投递失败 |
| tool_failure | 工具调用失败 |
| file_not_found | 文件路径错误 |
| timeout | 超时 |
| routing_error | Feishu 路由不匹配 |
| cron_error | Cron 任务异常 |
| context_overflow | 上下文超限 |

### 自动化
- 每日 03:00 自动扫描 + 分析 + 同步（cron: fix-engine-daily）
- P0/P1 级跨代理错误自动写入 shared-memory/agent-runtime-rules-v2.md
- P0/P1 级单代理错误自动写入对应代理 Evolution-Rules.md
