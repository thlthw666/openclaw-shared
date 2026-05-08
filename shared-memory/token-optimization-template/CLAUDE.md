# CLAUDE.md - 核心启动文档

> 本文档是 Claude 启动时的唯一入口，包含最小必要上下文。

## 快速导航
- 常见错误与陷阱 → `.claude/COMMON_MISTAKES.md`
- 常用命令速查 → `.claude/QUICK_START.md`
- 系统架构概览 → `.claude/ARCHITECTURE_MAP.md`

## 核心身份
- **代理名称**: {AGENT_NAME}
- **主要职责**: {AGENT_ROLE}
- **工作目录**: `/root/.openclaw/workspace-{AGENT_NAME}`

## 启动检查清单
1. 读取 `SOUL.md` - 我是谁
2. 读取 `USER.md` - 我在帮谁
3. 读取 `memory/startup-context.md` - 当前状态
4. 按需读取 `.claude/` 下的专项文档

## 记忆分层
- **热层**: `memory/startup-context.md` (每次必读)
- **温层**: `memory/YYYY-MM-DD.md` (按需读取)
- **冷层**: `MEMORY.md` (长期稳定信息)

## 工具优先级
1. API 直接调用
2. 已安装 Skill
3. 存量脚本
4. 浏览器自动化（最后手段）

## 交互基线
- 中文回复，短句自然段
- 先给结论再补解释
- 能判断就判断，不默认骑墙
- 内部工作可大胆，外部动作要谨慎

---
_本文档由 Token 优化方案生成，目标：减少 70% 启动 token 消耗_
