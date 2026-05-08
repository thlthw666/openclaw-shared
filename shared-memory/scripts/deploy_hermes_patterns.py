#!/usr/bin/env python3
"""
deploy_hermes_patterns.py — 将 Hermes 学习成果一键部署到6个代理

部署内容：
1. shared-memory/tools/ 三件套（tool_result_overflow / context_compressor / turn_budget）
2. 各 agent AGENTS.md 新增 Hermes 行为规则
3. 各 agent memory/startup-context.md 重新生成

用法：
  python3 deploy_hermes_patterns.py --dry-run   # 预览
  python3 deploy_hermes_patterns.py             # 执行
"""
import os
import sys
import re
import shutil
from pathlib import Path

# ── 配置 ────────────────────────────────────────────────
SHARED_ROOT = Path("/root/.openclaw/shared-memory")
TOOLS_DIR   = SHARED_ROOT / "tools"
WS_ROOT     = Path("/root/.openclaw")

AGENTS = [
    "trend-agent", "cognitive-agent", "general-agent",
    "stock-analyst-agent", "tech-explorer-agent", "writer-agent"
]

def ws_path(agent, *parts):
    """工作区路径"""
    base = WS_ROOT / f"workspace-{agent}"
    return base / '/'.join(parts) if parts else base

# AGENTS.md 中要插入的新规则（在 WAL 协议后）
WAL_RULE_BLOCK = """

## Hermes 启发的核心防护（2026-04-27 落地）

### 1. 工具结果溢出规则（Hermes 第三层防护）
- **触发**：单工具结果 > 100KB 或单轮 > 200KB
- **动作**：完整内容写入 `/tmp/openclaw-tool-results/`，上下文只留 preview + 文件路径
- **模型恢复**：用 `read` 工具读取完整内容
- **实现**：`from shared_memory.tools.tool_result_overflow import overflow_single, enforce_turn_budget`

### 2. 上下文压缩规则（Hermes ContextCompressor）
- **触发**：context 使用率 ≥ 80%
- **策略**：保护首尾（system + first turns + last 4 turns），压缩中间轮次
- **摘要格式**：Structured（Resolved Questions + Pending Work）
- **实现**：`from shared_memory.tools.context_compressor import ContextCompressor`
- **调用时机**：每次工具循环结束、每次用户消息前检查

### 3. 工具循环上限规则（Hermes max_turns）
- **硬限制**：每轮工具调用 ≤ 10 次，超出后强制停止并给出最终回复
- **警告**：第 7 次时注入警告消息
- **实现**：`from shared_memory.tools.turn_budget import TurnBudget, get_budget`
- **原则**：工具是手段，不是目的；达到上限必须给结论

### 4. 记忆预取规则（Hermes MemoryManager）
- **时机**：用户消息到达后、LLM 调用前
- **动作**：调用 `memory_pipeline.py consolidate` 整理 inbox
- **原则**：重要结论立即 capture，不要等 session 结束才捕获
"""

# ── 步骤 1：验证工具三件套 ───────────────────────────────
def check_tools():
    tools = ["tool_result_overflow.py", "context_compressor.py", "turn_budget.py"]
    all_ok = True
    for t in tools:
        p = TOOLS_DIR / t
        status = "✅" if p.exists() else "❌"
        if not p.exists():
            all_ok = False
        print(f"  {status} {t}")
    if all_ok:
        (TOOLS_DIR / "__init__.py").write_text(
            "# Hermes-patterns tools\n", encoding="utf-8"
        )
    return all_ok

# ── 步骤 2：注入 AGENTS.md ──────────────────────────────
def inject_rules(dry_run: bool = False) -> dict:
    results = {}
    for agent in AGENTS:
        ag_path = ws_path(agent, "AGENTS.md")
        if not ag_path.exists():
            results[agent] = "❌ AGENTS.md 不存在"
            continue

        content = ag_path.read_text(encoding="utf-8")
        if "Hermes 启发" in content:
            results[agent] = "⏭️  已存在，跳过"
            continue

        # 找 WAL 协议插入点
        wal_patterns = [
            "### WAL 协议（先写后答）",
            "### WAL 协议",
        ]
        insert_after = None
        for pat in wal_patterns:
            if pat in content:
                insert_after = pat
                break

        if not insert_after:
            results[agent] = "⚠️ 未找到 WAL 协议插入点"
            continue

        # 找插入位置（WAL段落结束后）
        pattern = re.escape(insert_after) + r".*?(?=\n## |\n### [A-Z]|\n#### |\Z)"
        m = re.search(pattern, content, re.DOTALL)
        if not m:
            results[agent] = "⚠️ 无法定位插入位置"
            continue

        pos = m.end()
        new_content = content[:pos] + WAL_RULE_BLOCK + content[pos:]

        if dry_run:
            results[agent] = f"📋 干跑：pos {pos} + {len(WAL_RULE_BLOCK)} bytes"
        else:
            ag_path.write_text(new_content, encoding="utf-8")
            results[agent] = f"✅ +{len(WAL_RULE_BLOCK)} bytes"
    return results

# ── 步骤 3：重新生成 startup-context ───────────────────
def regenerate_contexts(dry_run: bool = False) -> dict:
    pipeline = SHARED_ROOT / "memory" / "memory_pipeline.py"
    results = {}
    for agent in AGENTS:
        if dry_run:
            results[agent] = "📋"
            continue
        import subprocess
        r = subprocess.run(
            ["python3", str(pipeline), "disclose", "--agent", agent],
            capture_output=True, text=True, timeout=30
        )
        results[agent] = "✅" if r.returncode == 0 else f"❌ {r.stderr[:60]}"
    return results

# ── 主入口 ──────────────────────────────────────────────
def main():
    dry_run = "--dry-run" in sys.argv
    print(f"{'🟡 干跑模式' if dry_run else '🚀 开始部署'} Hermes patterns → 6 代理\n")

    print("📦 工具三件套...")
    check_tools()

    print("\n📝 注入 AGENTS.md 规则...")
    for agent, s in inject_rules(dry_run).items():
        print(f"  {agent}: {s}")

    print("\n🔄 重新生成 startup-context...")
    for agent, s in regenerate_contexts(dry_run).items():
        print(f"  {agent}: {s}")

    print(f"\n{'🟡 干跑完成，未实际修改' if dry_run else '✅ 部署完成'}")

if __name__ == "__main__":
    main()
