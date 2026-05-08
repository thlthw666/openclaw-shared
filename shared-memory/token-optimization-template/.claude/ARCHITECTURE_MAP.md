# 系统架构概览

## 六代理结构
```
OpenClaw 系统
├── general-agent (主协调者)
├── trend-agent (热点巡检)
├── stock-analyst-agent (股票分析)
├── writer-agent (内容创作)
├── cognitive-agent (认知分析)
└── tech-explorer-agent (技术探索)
```

## 目录布局
```
/root/.openclaw/
├── workspace-{agent}/ (各代理工作区)
│   ├── AGENTS.md (行为规则)
│   ├── SOUL.md (身份定义)
│   ├── MEMORY.md (长期记忆)
│   ├── memory/ (日志与碎片)
│   └── .claude/ (Token 优化文档)
├── shared-memory/ (跨代理共享)
│   ├── six-agents-skill-graph-sync-protocol.md
│   ├── capability-index.json
│   └── task-graph.json
├── skills/ (技能库)
├── brain/ (实体索引)
└── logs/ (系统日志)
```

## 记忆分层
```
热层 (每次必读)
└── memory/startup-context.md

温层 (按需读取)
├── memory/YYYY-MM-DD.md (当日日志)
└── memory/YYYY-MM-DD-HHMM.md (碎片文件)

冷层 (长期稳定)
├── MEMORY.md (持久记忆)
└── memory-system/ (系统级记忆)
```

## 核心协议
- **WAL 协议**: 先写后答（修正/偏好/决策先写文件再回复）
- **Skill Policy**: 执行前先查 Skill
- **记忆管道**: 任务完成后立即 capture
- **批量操作**: 每批 ≤20 个文件，间隔 ≥2 秒
- **技能变动**: 必须同步技能图谱

## 工具优先级
```
1. API 直接调用
2. 已安装 Skill
3. 存量脚本
4. 浏览器自动化（最后手段）
```

## 关键路径
```
用户请求
  ↓
信号扫描 (LONG_TASK / FEISHU_DELIVERY / DANGEROUS_OPS 等)
  ↓
按需读取对应 guidance 文件
  ↓
执行任务
  ↓
Checkpoint (每 3-5 次工具调用)
  ↓
交付 + Writeback
```

---
_本文档由 Token 优化方案生成，目标：快速理解系统架构_
