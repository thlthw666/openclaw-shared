#!/usr/bin/env python3
"""
Governor Harness Optimizer — Meta-Harness 风格的自我优化循环

基于 Stanford Meta-Harness 论文思想：
- Governor 定期收集 Agent 执行日志
- 分析失败模式，追溯到具体的 harness 决策
- 提出优化建议并自动应用（或人工审批）

核心循环：
1. Collect: 收集近期执行日志和轨迹
2. Diagnose: 追溯失败根因到 harness 配置
3. Propose: 提出具体的 harness 改进
4. Apply/Evaluate: 应用改进并评估效果
"""

import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

TRAJECTORY_DIR = Path("/root/.openclaw/brain/.trajectories")
HARNESS_CONFIG_DIR = Path("/root/.openclaw/shared-memory/governor-harnesses")
PROPOSALS_DIR = Path("/root/.openclaw/shared-memory/governor-proposals")


class HarnessDiagnostic:
    """诊断一个具体的 harness 失败"""
    
    # 失败模式 → harness 决策映射
    FAILURE_PATTERNS = {
        "timeout": [
            "active-memory timeout 设置过长",
            "tool timeout 未针对慢速工具调优",
            "context window 管理不当导致长尾延迟",
        ],
        "context_overflow": [
            "context pruning 阈值过低",
            "memory 持久化频率过高",
            "未启用 context 压缩",
        ],
        "tool_not_found": [
            "tool alias 配置缺失",
            "skill 路径配置错误",
            "tool permission 未正确设置",
        ],
        "auth_failure": [
            "api key 环境变量未正确注入",
            "token refresh 逻辑缺失",
            "auth header 格式错误",
        ],
        "model_fallback_fail": [
            "fallback 链配置不完整",
            "fallback 模型 API 不兼容",
            "fallback 超时设置过短",
        ],
    }
    
    @classmethod
    def diagnose(cls, trajectory: dict) -> list:
        """诊断单条轨迹的失败根因"""
        failures = []
        error = trajectory.get("error", "")
        tool_calls = trajectory.get("tool_calls", [])
        
        if not error:
            return failures
        
        # 模式匹配
        for pattern, suggestions in cls.FAILURE_PATTERNS.items():
            if pattern in error.lower():
                failures.append({
                    "pattern": pattern,
                    "error": error,
                    "suggestions": suggestions,
                    "trajectory_id": trajectory.get("task_id"),
                })
        
        # 工具调用超时诊断
        for call in tool_calls:
            if call.get("duration_ms", 0) > 30000:  # >30s 判定为慢
                failures.append({
                    "pattern": "slow_tool",
                    "error": f"Tool {call['tool']} took {call['duration_ms']}ms",
                    "suggestions": [
                        f"Optimize {call['tool']} timeout",
                        "Consider caching for repeated calls",
                        "Parallelize if possible",
                    ],
                    "trajectory_id": trajectory.get("task_id"),
                })
        
        return failures


class HarnessOptimizer:
    """Harness 优化器"""
    
    def __init__(self, agent: str = None):
        self.agent = agent
        self.harness_dir = HARNESS_CONFIG_DIR / (agent or "all")
        self.proposals_dir = PROPOSALS_DIR / (agent or "all")
        self.harness_dir.mkdir(parents=True, exist_ok=True)
        self.proposals_dir.mkdir(parents=True, exist_ok=True)
    
    def collect_recent_failures(self, days: int = 7) -> list:
        """收集近期失败轨迹"""
        from trajectory_v2 import TrajectoryLogger
        
        cutoff = datetime.now() - timedelta(days=days)
        trajectories = TrajectoryLogger.query(agent=self.agent, limit=200)
        
        failures = []
        for traj in trajectories:
            if not traj.get("success", True):
                started = datetime.fromisoformat(traj["started_at"])
                if started >= cutoff:
                    failures.append(traj)
        
        return failures
    
    def diagnose_failures(self, failures: list) -> list:
        """诊断所有失败，找出 harness 问题"""
        all_diagnostics = []
        
        for failure in failures:
            diagnostics = HarnessDiagnostic.diagnose(failure)
            all_diagnostics.extend(diagnostics)
        
        # 按模式聚合
        pattern_counts = {}
        for diag in all_diagnostics:
            pattern = diag["pattern"]
            if pattern not in pattern_counts:
                pattern_counts[pattern] = {
                    "pattern": pattern,
                    "count": 0,
                    "examples": [],
                    "suggestions": diag["suggestions"],
                }
            pattern_counts[pattern]["count"] += 1
            if len(pattern_counts[pattern]["examples"]) < 3:
                pattern_counts[pattern]["examples"].append(diag["trajectory_id"])
        
        return list(pattern_counts.values())
    
    def generate_proposal(self, diagnostics: list) -> dict:
        """基于诊断生成优化建议"""
        if not diagnostics:
            return {"status": "no_issues", "proposals": []}
        
        proposals = []
        
        for diag in sorted(diagnostics, key=lambda x: x["count"], reverse=True):
            # 生成具体的配置变更建议
            proposal = {
                "id": f"harness-{datetime.now().strftime('%Y%m%d%H%M')}-{diag['pattern']}",
                "pattern": diag["pattern"],
                "impact": "high" if diag["count"] >= 3 else "medium",
                "count": diag["count"],
                "examples": diag["examples"],
                "suggestions": diag["suggestions"],
                "config_changes": self._suggest_config_changes(diag),
                "created_at": datetime.now().isoformat(),
                "status": "pending",
            }
            proposals.append(proposal)
        
        return {
            "status": "proposals_generated",
            "agent": self.agent,
            "proposals": proposals,
            "summary": f"Found {len(proposals)} harness optimization opportunities",
        }
    
    def _suggest_config_changes(self, diag: dict) -> list:
        """针对具体诊断给出配置变更建议"""
        pattern = diag["pattern"]
        
        changes = {
            "timeout": [
                {
                    "path": "agents.{agent}.plugins.active-memory.config.timeoutMs",
                    "current": "20000",
                    "suggested": "10000",
                    "reason": "Reduce blocking time for memory lookups",
                },
            ],
            "context_overflow": [
                {
                    "path": "agents.{agent}.contextPruning.mode",
                    "current": "cache-ttl",
                    "suggested": "aggressive",
                    "reason": "More aggressive context pruning to prevent overflow",
                },
            ],
            "slow_tool": [
                {
                    "path": "agents.{agent}.tools.exec.timeout",
                    "current": "60",
                    "suggested": "120",
                    "reason": "Allow more time for slow operations",
                },
            ],
            "model_fallback_fail": [
                {
                    "path": "agents.{agent}.model.fallback",
                    "current": "[]",
                    "suggested": "['minimax/MiniMax-M2.7-highspeed']",
                    "reason": "Add fallback model to prevent total failure",
                },
            ],
        }
        
        return changes.get(pattern, [])
    
    def save_proposal(self, proposal: dict):
        """保存优化建议"""
        filename = f"{proposal['id']}.json"
        filepath = self.proposals_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(proposal, f, ensure_ascii=False, indent=2)
        
        return filepath
    
    def apply_proposal(self, proposal_id: str, dry_run: bool = True) -> dict:
        """应用优化建议"""
        filepath = self.proposals_dir / f"{proposal_id}.json"
        
        if not filepath.exists():
            return {"status": "error", "message": f"Proposal {proposal_id} not found"}
        
        with open(filepath, 'r', encoding='utf-8') as f:
            proposal = json.load(f)
        
        if proposal.get("status") == "applied":
            return {"status": "already_applied", "proposal": proposal}
        
        results = []
        for change in proposal.get("config_changes", []):
            if dry_run:
                results.append({
                    "change": change,
                    "status": "would_apply" if not dry_run else "simulated",
                })
            else:
                # TODO: 实际应用配置变更
                # 需要调用 openclaw config API 或直接修改 openclaw.json
                results.append({
                    "change": change,
                    "status": "applied",
                    "applied_at": datetime.now().isoformat(),
                })
        
        proposal["status"] = "applied"
        proposal["applied_at"] = datetime.now().isoformat()
        proposal["applied_results"] = results
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(proposal, f, ensure_ascii=False, indent=2)
        
        return {"status": "applied", "proposal": proposal, "results": results}


def run_optimization_cycle(agent: str = None, apply: bool = False) -> dict:
    """运行一个完整的优化循环"""
    optimizer = HarnessOptimizer(agent)
    
    # 1. Collect
    failures = optimizer.collect_recent_failures()
    
    # 2. Diagnose
    diagnostics = optimizer.diagnose_failures(failures)
    
    # 3. Propose
    proposal_result = optimizer.generate_proposal(diagnostics)
    
    # 4. Save
    if proposal_result.get("proposals"):
        for proposal in proposal_result["proposals"]:
            optimizer.save_proposal(proposal)
    
    # 5. Apply (optional)
    applied = []
    if apply:
        for proposal in proposal_result.get("proposals", []):
            if proposal.get("impact") == "high":
                result = optimizer.apply_proposal(proposal["id"], dry_run=False)
                applied.append(result)
    
    return {
        "agent": agent,
        "failures_collected": len(failures),
        "diagnostics": diagnostics,
        "proposals_generated": len(proposal_result.get("proposals", [])),
        "proposals_applied": len(applied),
        "timestamp": datetime.now().isoformat(),
    }


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python3 governor-harness-optimizer.py run [--agent <name>] [--apply]")
        print("  python3 governor-harness-optimizer.py list-proposals [--agent <name>]")
        print("  python3 governor-harness-optimizer.py apply <proposal_id>")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "run":
        agent = None
        apply = False
        for i, arg in enumerate(sys.argv[2:], 2):
            if arg == "--agent" and i + 1 < len(sys.argv):
                agent = sys.argv[i + 1]
            elif arg == "--apply":
                apply = True
        
        result = run_optimization_cycle(agent, apply)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    
    elif cmd == "list-proposals":
        agent = None
        for i, arg in enumerate(sys.argv[2:], 2):
            if arg == "--agent" and i + 1 < len(sys.argv):
                agent = sys.argv[i + 1]
        
        proposals_dir = PROPOSALS_DIR / (agent or "all")
        if proposals_dir.exists():
            proposals = list(proposals_dir.glob("*.json"))
            print(f"Found {len(proposals)} proposals")
            for p in sorted(proposals, key=lambda x: x.stat().st_mtime, reverse=True)[:10]:
                with open(p, 'r') as f:
                    data = json.load(f)
                    print(f"  [{data['status']}] {data['id']} - {data['pattern']} (impact: {data.get('impact')})")
        else:
            print("No proposals found")
    
    elif cmd == "apply":
        if len(sys.argv) < 3:
            print("Usage: python3 governor-harness-optimizer.py apply <proposal_id>")
            sys.exit(1)
        
        proposal_id = sys.argv[2]
        optimizer = HarnessOptimizer()
        result = optimizer.apply_proposal(proposal_id, dry_run=False)
        print(json.dumps(result, indent=2, ensure_ascii=False))
