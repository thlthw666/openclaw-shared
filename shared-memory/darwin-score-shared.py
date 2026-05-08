#!/usr/bin/env python3
"""
darwin-score-shared.py — 六代理共享达尔文进化评分

统一评分入口，支持：
1. 单代理评分：python3 darwin-score-shared.py --agent tech-explorer-agent
2. 全局评分：python3 darwin-score-shared.py --all
3. 对比评分：python3 darwin-score-shared.py --compare

评分维度（四维）：
- Skill 进化（30%）：.learnings 沉淀 + evolution.json 更新
- Brain 进化（35%）：实体增长 + lint 健康度
- Trajectory 复盘（15%）：Hermes Action+Observation 日志质量
- 棘轮纪律（20%）：snapshot/revert 机制使用情况

设计原则：
- 共享层统一评分逻辑，各代理只需声明参与
- 支持代理级差异化权重（如 trend-agent 可调高 Trajectory 权重）
- 自动生成周报，推送到飞书
"""

import argparse
import json
import os
import re
from datetime import datetime, timedelta
from pathlib import Path

BRAIN = Path("/root/.openclaw/brain")
SHARED_MEMORY = Path("/root/.openclaw/shared-memory")
SKILLS_DIR = Path("/root/.openclaw/skills")
TODAY = datetime.now()
WEEK_START = (TODAY - timedelta(days=7)).strftime("%Y-%m-%d")

AGENTS = [
    "tech-explorer-agent",
    "general-agent",
    "cognitive-agent",
    "trend-agent",
    "stock-analyst-agent",
    "writer-agent",
]

# 代理级权重差异化配置
AGENT_WEIGHTS = {
    "default": {"skill": 0.30, "brain": 0.35, "trajectory": 0.15, "ratchet": 0.20},
    "trend-agent": {"skill": 0.25, "brain": 0.30, "trajectory": 0.25, "ratchet": 0.20},  # 趋势代理加强 Trajectory
    "stock-analyst-agent": {"skill": 0.25, "brain": 0.30, "trajectory": 0.25, "ratchet": 0.20},  # 股票分析加强 Trajectory
}


def get_workspace(agent: str) -> Path:
    """获取代理 workspace 路径"""
    if agent == "general-agent":
        return Path(f"/root/.openclaw/workspace-main")
    return Path(f"/root/.openclaw/workspace-{agent}")


def score_skill_evolution(agent: str) -> tuple[float, list[str]]:
    """Skill 进化评分（满分 10）"""
    workspace = get_workspace(agent)
    score = 5.0
    evidence = []

    # 1. 检查 .learnings 目录（新经验沉淀）
    learnings_dir = workspace / ".learnings"
    if learnings_dir.exists():
        recent = [
            f for f in learnings_dir.glob("*.md")
            if datetime.fromtimestamp(f.stat().st_mtime) >= datetime.strptime(WEEK_START, "%Y-%m-%d")
        ]
        if len(recent) >= 5:
            score = 9.0
            evidence.append(f".learnings 本周: {len(recent)} 个 ✅")
        elif len(recent) >= 2:
            score = 7.5
            evidence.append(f".learnings 本周: {len(recent)} 个")
        elif len(recent) == 1:
            score = 6.5
            evidence.append(f".learnings 本周: {len(recent)} 个")
        else:
            evidence.append(f".learnings 本周: 0 个")

    # 2. 检查 evolution.json 数量（全局技能进化）
    evo_files = list(SKILLS_DIR.rglob("evolution.json"))
    if evo_files:
        score = max(score, 6.5)
        evidence.append(f"已进化 skill: {len(evo_files)} 个")

    # 3. 检查 skill 新增/更新（本周）
    try:
        skill_updates = 0
        for skill_dir in SKILLS_DIR.iterdir():
            if not skill_dir.is_dir():
                continue
            sk_md = skill_dir / "SKILL.md"
            if sk_md.exists() and datetime.fromtimestamp(sk_md.stat().st_mtime) >= datetime.strptime(WEEK_START, "%Y-%m-%d"):
                skill_updates += 1
        if skill_updates >= 3:
            score = max(score, 8.0)
            evidence.append(f"本周更新 skill: {skill_updates} 个")
        elif skill_updates > 0:
            evidence.append(f"本周更新 skill: {skill_updates} 个")
    except Exception:
        pass

    if not evidence:
        evidence.append("无 skill 进化数据，默认 5 分")
    return score, evidence


def score_brain_evolution(agent: str) -> tuple[float, list[str]]:
    """Brain 进化评分（满分 10）"""
    score = 5.0
    evidence = []

    # 1. brain/log.md 本周新增条目
    log_file = BRAIN / "log.md"
    if log_file.exists():
        try:
            content = log_file.read_text(encoding="utf-8")
            week_entries = [
                l for l in content.split('\n')
                if l.startswith('- **') and WEEK_START <= l[3:13] <= TODAY.strftime("%Y-%m-%d")
            ]
            if len(week_entries) >= 8:
                score = 9.0
                evidence.append(f"brain/log 本周: {len(week_entries)} 条 ✅")
            elif len(week_entries) >= 5:
                score = 8.0
                evidence.append(f"brain/log 本周: {len(week_entries)} 条")
            elif len(week_entries) >= 2:
                score = 7.0
                evidence.append(f"brain/log 本周: {len(week_entries)} 条")
            elif len(week_entries) >= 1:
                score = 6.0
                evidence.append(f"brain/log 本周: {len(week_entries)} 条")
        except Exception as e:
            evidence.append(f"brain/log 读取失败: {e}")

    # 2. 新增实体文件（本周）
    try:
        new_entities = [
            f for f in BRAIN.rglob("*.md")
            if f.name not in ("SCHEMA.md", "RESOLVER.md", "log.md", "index.md")
            and datetime.fromtimestamp(f.stat().st_mtime) >= datetime.strptime(WEEK_START, "%Y-%m-%d")
        ]
        if new_entities:
            score = max(score, 7.5)
            evidence.append(f"brain 新增实体: {len(new_entities)} 个")
    except:
        pass

    # 3. 快照数量（棘轮机制使用情况）
    snapshots = BRAIN / ".snapshots"
    if snapshots.exists():
        snap_count = len(list(snapshots.iterdir()))
        if snap_count >= 5:
            score = max(score, 8.5)
            evidence.append(f"快照存档: {snap_count} 个（棘轮活跃）✅")
        elif snap_count >= 1:
            score = max(score, 7.0)
            evidence.append(f"快照存档: {snap_count} 个")

    # 4. lint 健康度（共享层统一检查）
    try:
        import subprocess
        result = subprocess.run(
            ["python3", str(SHARED_MEMORY / "scripts/brain_lint.py")],
            capture_output=True, text=True, timeout=30,
            cwd=str(SHARED_MEMORY / "scripts")
        )
        output = result.stdout + result.stderr
        match = re.search(r'发现 (\d+) 个问题', output)
        issue_count = int(match.group(1)) if match else 0
        if issue_count == 0:
            score = max(score, 9.0)
            evidence.append("lint 全部通过 ✅")
        elif issue_count <= 4:
            score = max(score, 8.0)
            evidence.append(f"lint 问题: {issue_count} 个（轻微）")
        elif issue_count <= 10:
            score = max(score, 6.5)
            evidence.append(f"lint 问题: {issue_count} 个")
    except Exception as e:
        evidence.append(f"(lint 执行失败: {e})")

    if not evidence:
        evidence.append("无 brain 进化数据，默认 5 分")
    return score, evidence


def score_trajectory_reflection(agent: str) -> tuple[float, list[str]]:
    """Trajectory 复盘质量评分（满分 10）— Hermes 机制落地 + TTFT 监控"""
    score = 5.0
    evidence = []

    try:
        import subprocess
        traj_scripts = SHARED_MEMORY / "scripts"
        result = subprocess.run(
            ["python3", str(traj_scripts / "trajectory_reflect.py"), "--agent", agent, "--days", "7", "--output-json"],
            capture_output=True, text=True, timeout=30,
            cwd=str(traj_scripts),
            env={
                **os.environ,
                "PYTHONPATH": str(traj_scripts),
            }
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            total = data.get("summary", {}).get("total_calls", 0)
            success_rate = data.get("summary", {}).get("success_rate", 0)
            failures = data.get("summary", {}).get("failures", 0)
            repeated = data.get("repeated_failures", [])
            high_severity = [r for r in repeated if r.get("severity") == "high"]

            if total >= 100:
                score = 9.0
                evidence.append(f"轨迹记录充分: {total} 次/7天 ✅")
            elif total >= 30:
                score = 7.5
                evidence.append(f"轨迹记录: {total} 次/7天")
            elif total >= 5:
                score = 6.5
                evidence.append(f"轨迹记录: {total} 次/7天（初期）")
            else:
                score = 5.0
                evidence.append(f"轨迹记录极少: {total} 次（需推广）")

            if success_rate >= 95:
                evidence.append(f"执行成功率: {success_rate}% ✅")
            elif success_rate >= 80:
                evidence.append(f"执行成功率: {success_rate}%")
            else:
                score = max(5.0, score - 1)
                evidence.append(f"⚠️ 执行成功率偏低: {success_rate}%")

            if high_severity:
                evidence.append(f"🔴 高优先级重复失败: {len(high_severity)} 个（需立即修复）")
                score = max(5.0, score - 1)
            elif failures > 0:
                evidence.append(f"单次错误: {failures} 个（已记录模式）")

        else:
            evidence.append("(trajectory_reflect 执行失败)")
    except Exception as e:
        evidence.append(f"(Trajectory 评分异常: {e})")
    
    # 新增：TTFT 指标评估
    try:
        import sys
        sys.path.insert(0, "/root/.openclaw/shared-python")
        from trajectory_v2 import TrajectoryLogger
        
        # 查询最近 7 天的轨迹，统计 TTFT
        trajectories = TrajectoryLogger.query(agent=agent, limit=100)
        ttft_values = [t.get("ttft_ms") for t in trajectories if t.get("ttft_ms") is not None]
        
        if ttft_values:
            avg_ttft = sum(ttft_values) / len(ttft_values)
            p95_ttft = sorted(ttft_values)[int(len(ttft_values) * 0.95)] if len(ttft_values) > 1 else ttft_values[0]
            
            if avg_ttft < 3000:  # < 3秒
                score = min(10.0, score + 0.5)
                evidence.append(f"TTFT 平均: {avg_ttft/1000:.1f}s（优秀）✅")
            elif avg_ttft < 8000:  # < 8秒
                evidence.append(f"TTFT 平均: {avg_ttft/1000:.1f}s")
            else:
                score = max(5.0, score - 0.5)
                evidence.append(f"⚠️ TTFT 平均: {avg_ttft/1000:.1f}s（偏慢）")
            
            if p95_ttft > 15000:  # P95 > 15秒
                evidence.append(f"🔴 TTFT P95: {p95_ttft/1000:.1f}s（长尾严重）")
            else:
                evidence.append(f"TTFT P95: {p95_ttft/1000:.1f}s")
        else:
            evidence.append("(无 TTFT 数据)")
    except Exception as e:
        evidence.append(f"(TTFT 评估异常: {e})")

    if not evidence:
        evidence.append("无 Trajectory 数据，默认 5 分")
    return score, evidence


def score_ratchet_discipline(agent: str) -> tuple[float, list[str]]:
    """棘轮纪律评分（满分 10）"""
    score = 7.0
    evidence = []

    snapshots = BRAIN / ".snapshots"
    if not snapshots.exists():
        score = 5.0
        evidence.append("无快照记录，棘轮机制未启动")
        return score, evidence

    snap_count = len(list(snapshots.iterdir()))
    log_file = BRAIN / "log.md"

    # 检查是否有 revert 记录
    has_revert = False
    if log_file.exists():
        try:
            content = log_file.read_text(encoding="utf-8")
            has_revert = "revert" in content.lower()
        except:
            pass

    if snap_count >= 3:
        score = 8.5
        evidence.append(f"快照数量: {snap_count} 个，棘轮活跃")
        if has_revert:
            evidence.append("（含 revert 记录，说明真正执行过回滚）✅")
    elif snap_count >= 1:
        score = 7.0
        evidence.append(f"快照数量: {snap_count} 个")

    return score, evidence


def get_grade(score: float) -> str:
    if score >= 9.0:
        return "🏆 超出预期"
    elif score >= 7.0:
        return "✅ 良好"
    elif score >= 5.0:
        return "⚠️ 及格"
    elif score >= 3.0:
        return "🔴 较差"
    else:
        return "❌ 不合格"


def score_agent(agent: str, verbose: bool = False) -> dict:
    """评分单个代理"""
    weights = AGENT_WEIGHTS.get(agent, AGENT_WEIGHTS["default"])
    
    s_score, s_ev = score_skill_evolution(agent)
    b_score, b_ev = score_brain_evolution(agent)
    t_score, t_ev = score_trajectory_reflection(agent)
    r_score, r_ev = score_ratchet_discipline(agent)
    
    scores = [
        ("Skill 进化", s_score, s_ev, weights["skill"]),
        ("Brain 进化", b_score, b_ev, weights["brain"]),
        ("Trajectory 复盘", t_score, t_ev, weights["trajectory"]),
        ("棘轮纪律", r_score, r_ev, weights["ratchet"]),
    ]
    
    total = sum(s[1] * s[3] for s in scores)
    total = round(total, 2)
    
    return {
        "agent": agent,
        "total": total,
        "grade": get_grade(total),
        "scores": scores,
        "weights": weights,
    }


def generate_report(agent: str = None, all_agents: bool = False, compare: bool = False, verbose: bool = False):
    """生成达尔文进化评分报告"""
    
    if all_agents or compare:
        results = [score_agent(a, verbose) for a in AGENTS]
        results.sort(key=lambda x: x["total"], reverse=True)
        
        lines = [
            f"🧬 **六代理达尔文进化评分 — {TODAY.strftime('%Y-%m-%d')}**",
            "",
            f"评估周期：{WEEK_START} ~ {TODAY.strftime('%Y-%m-%d')}",
            "",
            "```",
            f"{'代理':<22} {'综合得分':>8} {'评级':<12}",
            "─" * 50,
        ]
        for r in results:
            lines.append(f"{r['agent']:<22} {r['total']:>8.2f} {r['grade']:<12}")
        lines.append("```")
        lines.append("")
        
        if verbose:
            lines.append("**详细评分：**")
            for r in results:
                lines.append(f"\n### {r['agent']} ({r['total']:.2f}/10)")
                lines.append("```")
                lines.append(f"{'维度':<14} {'得分':>6} {'权重':>6} {'加权':>6}")
                lines.append("─" * 42)
                for name, sc, ev, wt in r["scores"]:
                    lines.append(f"{name:<14} {sc:>6.1f} {int(wt*100):>5}%  {sc*wt:>6.2f}")
                lines.append("```")
                lines.append("**证据：**")
                for name, sc, ev, _ in r["scores"]:
                    lines.append(f"  📊 {name}（{sc:.1f}分）：")
                    for e in ev:
                        lines.append(f"     • {e}")
        
        lines.append("")
        lines.append("---")
        lines.append(f"_由 darwin-score-shared.py 生成 | {TODAY.strftime('%Y-%m-%d %H:%M')}_")
        
        return "\n".join(lines)
    
    elif agent:
        result = score_agent(agent, verbose)
        
        lines = [
            f"🧬 **达尔文进化评分 — {agent} — {TODAY.strftime('%Y-%m-%d')}**",
            "",
            f"评估周期：{WEEK_START} ~ {TODAY.strftime('%Y-%m-%d')}",
            "",
            "```",
            f"{'维度':<14} {'得分':>6} {'权重':>6} {'加权':>6}",
            "─" * 42,
        ]
        for name, sc, ev, wt in result["scores"]:
            lines.append(f"{name:<14} {sc:>6.1f} {int(wt*100):>5}%  {sc*wt:>6.2f}")
        lines.append("─" * 42)
        lines.append(f"{'综合评分':<14} {'':>6} {'':>6} {result['total']:>6.2f} / 10")
        lines.append("```")
        lines.append(f"**综合评级：{result['grade']}**")
        lines.append("")
        
        if verbose:
            lines.append("**证据详情：**")
            for name, sc, ev, _ in result["scores"]:
                lines.append(f"\n  📊 {name}（{sc:.1f}分）：")
                for e in ev:
                    lines.append(f"     • {e}")
        
        lines.append("")
        lines.append("---")
        lines.append(f"_由 darwin-score-shared.py 生成 | {TODAY.strftime('%Y-%m-%d %H:%M')}_")
        
        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="六代理共享达尔文进化评分")
    parser.add_argument("--agent", type=str, help="评分单个代理")
    parser.add_argument("--all", action="store_true", help="评分所有代理")
    parser.add_argument("--compare", action="store_true", help="对比所有代理")
    parser.add_argument("--verbose", action="store_true", help="显示详细证据")
    args = parser.parse_args()
    
    if not args.agent and not args.all and not args.compare:
        parser.print_help()
        return
    
    report = generate_report(args.agent, args.all, args.compare, args.verbose)
    print(report)


if __name__ == "__main__":
    main()
