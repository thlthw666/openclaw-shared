#!/usr/bin/env python3
"""
agents-drift-audit.py
检测 6 个代理的 AGENTS.md 是否偏离精简模板，guidance 模块是否过时。
输出：审计报告（pass / warn / action-needed）
"""

import os, hashlib, time, json
from pathlib import Path
from datetime import datetime, timedelta

AGENTS = [
    "general-agent", "writer-agent", "stock-analyst-agent",
    "cognitive-agent", "trend-agent", "tech-explorer-agent",
]
BASE = Path("/root/.openclaw")
TEMPLATE = BASE / "shared-memory/guidance/AGENTS-TEMPLATE.md"
GUIDANCE_DIR = BASE / "shared-memory/guidance"
LINE_THRESHOLD = 120  # 超过这个行数就算膨胀
STALE_DAYS = 30       # guidance 模块超过这个天数未修改就标记过时

def md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest() if path.exists() else ""

def check_bloat():
    """检查各代理 AGENTS.md 行数膨胀"""
    issues = []
    template_hash = md5(TEMPLATE)
    template_lines = len(TEMPLATE.read_text().splitlines()) if TEMPLATE.exists() else 0

    for agent in AGENTS:
        agents_md = BASE / f"workspace-{agent}/AGENTS.md"
        if not agents_md.exists():
            issues.append({"agent": agent, "type": "missing", "detail": "AGENTS.md not found"})
            continue

        lines = len(agents_md.read_text().splitlines())
        agent_hash = md5(agents_md)
        drifted = agent_hash != template_hash

        if lines > LINE_THRESHOLD:
            issues.append({
                "agent": agent, "type": "bloat",
                "detail": f"{lines}L (threshold={LINE_THRESHOLD}L)",
                "drifted": drifted,
            })
        elif drifted:
            issues.append({
                "agent": agent, "type": "drift",
                "detail": f"{lines}L, hash differs from template",
            })

    return issues

def check_stale_modules():
    """检查 guidance 模块是否过时"""
    issues = []
    cutoff = time.time() - STALE_DAYS * 86400

    for f in sorted(GUIDANCE_DIR.glob("*.md")):
        if f.name.startswith("AGENTS-TEMPLATE"):
            continue
        mtime = f.stat().st_mtime
        if mtime < cutoff:
            age = int((time.time() - mtime) / 86400)
            issues.append({
                "module": f.name, "type": "stale",
                "detail": f"last modified {age} days ago",
            })

    return issues

def check_sync():
    """检查六个代理的 AGENTS.md 是否彼此一致"""
    hashes = {}
    for agent in AGENTS:
        p = BASE / f"workspace-{agent}/AGENTS.md"
        if p.exists():
            hashes[agent] = md5(p)

    unique = set(hashes.values())
    if len(unique) > 1:
        groups = {}
        for agent, h in hashes.items():
            groups.setdefault(h, []).append(agent)
        return [{"type": "desync", "detail": f"{len(unique)} variants", "groups": groups}]
    return []

def main():
    print(f"=== AGENTS.md Drift Audit — {datetime.now().strftime('%Y-%m-%d %H:%M')} ===\n")

    bloat = check_bloat()
    stale = check_stale_modules()
    sync = check_sync()

    all_issues = bloat + stale + sync
    status = "pass" if not all_issues else ("warn" if len(all_issues) <= 2 else "action-needed")

    if not all_issues:
        print("✅ All clear. No bloat, no drift, no stale modules.")
    else:
        for issue in all_issues:
            icon = "🔴" if issue["type"] in ("bloat", "desync") else "🟡"
            label = issue.get("agent") or issue.get("module") or "system"
            print(f"{icon} [{issue['type']}] {label}: {issue['detail']}")

    print(f"\nStatus: {status} | Agents: {len(AGENTS)} | Modules: {len(list(GUIDANCE_DIR.glob('*.md')))-1}")
    return 0 if status == "pass" else 1

if __name__ == "__main__":
    exit(main())
