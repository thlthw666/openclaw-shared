#!/usr/bin/env python3
"""
trajectory_reflect.py — 基于执行轨迹的复盘工具（Hermes Trajectory 机制）

用 Trajectory 日志（Action + Observation）替代聊天记录做复盘。
发现错误模式 → 提出改进建议 → 写入 evolution.json。

用法:
  python3 trajectory_reflect.py
  python3 trajectory_reflect.py --days 7
  python3 trajectory_reflect.py --agent tech-explorer-agent
  python3 trajectory_reflect.py --auto-patch --skill yt-dlp
"""

import argparse
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from trajectory_logger import query, summarize_recent

BRAIN = Path("/root/.openclaw/brain")
AGENT = "tech-explorer-agent"


def extract_error_patterns(entries: list[dict]) -> list[dict]:
    """从 trajectory 日志中提取错误模式"""
    errors = [e for e in entries if e.get("error")]
    patterns = []

    for e in errors:
        error_msg = e.get("error", "")
        action = e.get("action", "")
        params = e.get("params", {})

        # 识别常见错误模式
        pattern = {
            "error_msg": error_msg[:200],
            "action": action,
            "params_summary": {k: str(v)[:50] for k, v in list(params.items())[:3]},
            "timestamp": e.get("ts", ""),
            "agent": e.get("agent", ""),
            "suggestion": _suggest_fix(action, error_msg),
        }
        patterns.append(pattern)

    return patterns


def _suggest_fix(action: str, error_msg: str) -> str:
    """根据错误类型生成修复建议"""
    error_lower = error_msg.lower()

    if "permission denied" in error_lower or "access denied" in error_lower:
        return "检查文件权限或使用 elevated 模式"
    if "not found" in error_lower or "no such file" in error_lower:
        return "先确认文件/路径存在再执行"
    if "timeout" in error_lower:
        return "增加 timeout 参数或检查网络"
    if "syntax error" in error_lower or "parse error" in error_lower:
        return "检查语法/参数格式"
    if "connection" in error_lower:
        return "检查服务连接或 API 可用性"
    if "memory" in error_lower or "out of memory" in error_lower:
        return "拆分任务为更小的步骤"
    if "keyboard interrupt" in error_lower or "keyboardquit" in error_lower:
        return "用户中断，不记录"
    return "检查工具参数和网络"


def find_repeated_failures(entries: list[dict], threshold: int = 2) -> list[dict]:
    """找到重复失败的模式（同一种 action + 同一种错误）"""
    error_counts = {}
    for e in entries:
        if not e.get("error"):
            continue
        key = (e.get("action"), e.get("error", "")[:100])
        error_counts[key] = error_counts.get(key, 0) + 1

    repeated = []
    for (action, error), count in error_counts.items():
        if count >= threshold:
            repeated.append({
                "action": action,
                "error": error,
                "count": count,
                "severity": "high" if count >= 3 else "medium",
                "suggestion": _suggest_fix(action, error),
            })
    return sorted(repeated, key=lambda x: -x["count"])


def generate_insights(entries: list[dict]) -> dict:
    """生成复盘洞察"""
    total = len(entries)
    success = sum(1 for e in entries if e.get("success"))
    errors = [e for e in entries if e.get("error")]

    insights = {
        "summary": {
            "total_calls": total,
            "success": success,
            "failures": len(errors),
            "success_rate": round(success / total * 100, 1) if total > 0 else 0,
        },
        "error_patterns": extract_error_patterns(errors),
        "repeated_failures": find_repeated_failures(entries),
        "slow_calls": sorted(entries, key=lambda x: -x.get("duration_ms", 0))[:5],
        "action_stats": _action_stats(entries),
    }
    return insights


def _action_stats(entries: list[dict]) -> dict:
    """按 action 类型统计"""
    stats = {}
    for e in entries:
        a = e.get("action", "unknown")
        if a not in stats:
            stats[a] = {"total": 0, "success": 0, "errors": 0, "avg_duration_ms": 0}
        stats[a]["total"] += 1
        if e.get("success"):
            stats[a]["success"] += 1
        else:
            stats[a]["errors"] += 1
        stats[a]["avg_duration_ms"] = (
            (stats[a]["avg_duration_ms"] * (stats[a]["total"] - 1) + e.get("duration_ms", 0))
            / stats[a]["total"]
        )
    return stats


def format_report(insights: dict, days: int) -> str:
    """格式化复盘报告"""
    summary = insights["summary"]
    lines = [
        f"🧭 **Trajectory 复盘报告 — 近 {days} 天**",
        "",
        f"**总体：** {summary['total_calls']} 次调用 | 成功率 {summary['success_rate']}% | 失败 {summary['failures']} 次",
        "",
    ]

    # 重复失败（高优先级）
    repeated = insights.get("repeated_failures", [])
    if repeated:
        lines.append("🔴 **重复失败（需立即修复）:**")
        for r in repeated:
            severity_icon = "🔴" if r["severity"] == "high" else "🟡"
            lines.append(f"  {severity_icon} [{r['action']}] 失败 {r['count']} 次: {r['error'][:80]}")
            lines.append(f"     → {r['suggestion']}")
        lines.append("")

    # 单次错误模式
    patterns = insights.get("error_patterns", [])
    if patterns:
        lines.append(f"⚠️ **错误模式（共 {len(patterns)} 个）:**")
        for p in patterns[:10]:
            lines.append(f"  • [{p['action']}] {p['error_msg'][:100]}")
            lines.append(f"    → {p['suggestion']}")
        lines.append("")

    # 慢调用
    slow = insights.get("slow_calls", [])
    if slow:
        lines.append("🐌 **最慢 5 次调用:**")
        for s in slow:
            ms = s.get("duration_ms", 0)
            icon = "⚠️" if ms > 30000 else "  "
            lines.append(f"  {icon} {s.get('action')} | {ms}ms | {s.get('observation', '')[:60]}")
        lines.append("")

    # Action 统计
    stats = insights.get("action_stats", {})
    if stats:
        lines.append("📊 **Action 统计:**")
        for action, stat in sorted(stats.items(), key=lambda x: -x[1]["total"])[:8]:
            err_pct = round(stat["errors"] / stat["total"] * 100, 1) if stat["total"] > 0 else 0
            icon = "✅" if err_pct == 0 else "⚠️" if err_pct < 20 else "🔴"
            lines.append(
                f"  {icon} {action:<20} 总量:{stat['total']:>3} 成功率:{100-err_pct:>5.1f}% "
                f"平均:{stat['avg_duration_ms']:>7.0f}ms"
            )

    lines.append("")
    lines.append(f"_由 trajectory_reflect.py 生成 | {datetime.now().strftime('%Y-%m-%d %H:%M')}_")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="基于执行轨迹的复盘")
    parser.add_argument("--days", type=int, default=3, help="复盘时间范围（天）")
    parser.add_argument("--agent", default=None, help="只看指定 agent")
    parser.add_argument("--output-json", action="store_true", help="输出 JSON 格式")
    args = parser.parse_args()

    date_start = (datetime.now() - timedelta(days=args.days)).date().isoformat()
    entries = query(date_start=date_start, limit=1000, agent=args.agent)
    insights = generate_insights(entries)

    if args.output_json:
        print(json.dumps(insights, ensure_ascii=False, indent=2))
        return

    report = format_report(insights, args.days)
    print(report)

    # 如果有高优先级重复失败，打印警告
    high_severity = [r for r in insights.get("repeated_failures", []) if r["severity"] == "high"]
    if high_severity:
        print(f"\n🚨 警告: 发现 {len(high_severity)} 个高优先级重复失败，建议立即修复！")


if __name__ == "__main__":
    main()
