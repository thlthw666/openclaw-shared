#!/usr/bin/env python3
"""
Governor Self-Optimizer - Governor's self-optimization loop

Runs nightly based on Meta-Harness paper:
1. Collect past 24h execution traces
2. Diagnose failure patterns, trace back to harness config
3. Generate optimization suggestions (manual approval or auto-apply)
4. Evaluate optimization effects

Usage:
  python3 governor-self-optimizer.py run [--agent <name>] [--notify]
  python3 governor-self-optimizer.py report [--agent <name>]
"""

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, '/root/.openclaw/shared-python')
from trajectory_v2 import TrajectoryLogger
from governor_harness_optimizer import HarnessOptimizer, run_optimization_cycle


def generate_optimizer_report(agent: str = None) -> dict:
    optimizer = HarnessOptimizer(agent)
    failures = optimizer.collect_recent_failures(days=1)
    diagnostics = optimizer.diagnose_failures(failures)
    proposal_result = optimizer.generate_proposal(diagnostics)
    
    total_calls = len(TrajectoryLogger.query(agent=agent, limit=1000))
    
    return {
        "agent": agent or "all",
        "period": "past_24h",
        "total_calls": len(failures),
        "failure_count": len(failures),
        "failure_rate": len(failures) / max(total_calls, 1),
        "top_issues": diagnostics[:5] if diagnostics else [],
        "proposals": proposal_result.get("proposals", [])[:3],
        "recommendations": generate_recommendations(diagnostics),
        "timestamp": datetime.now().isoformat(),
    }


def generate_recommendations(diagnostics: list) -> list:
    recs = []
    for diag in diagnostics[:5]:
        pattern = diag["pattern"]
        count = diag["count"]
        
        rec = {
            "priority": "high" if count >= 3 else "medium",
            "issue": f"{pattern} occurred {count} times",
            "action": diag["suggestions"][0] if diag["suggestions"] else "Investigate further",
            "auto_actionable": pattern in ["timeout", "slow_tool", "model_fallback_fail"],
        }
        recs.append(rec)
    
    return recs


def format_report_text(report: dict) -> str:
    lines = [
        f"Governor Harness Optimization Report - {report['agent']}",
        f"Period: past 24 hours",
        "",
        f"Total calls: {report['total_calls']}",
        f"Failures: {report['failure_count']}",
        f"Failure rate: {report['failure_rate']*100:.1f}%",
        "",
    ]
    
    if report["top_issues"]:
        lines.append("Top Issues:")
        for i, issue in enumerate(report["top_issues"], 1):
            lines.append(f"{i}. [{issue['pattern']}] x{issue['count']}")
            if issue["suggestions"]:
                lines.append(f"   -> {issue['suggestions'][0]}")
    
    if report["recommendations"]:
        lines.append("")
        lines.append("Recommendations:")
        for i, rec in enumerate(report["recommendations"], 1):
            auto = " [auto]" if rec["auto_actionable"] else ""
            lines.append(f"{i}. {rec['issue']}{auto}")
            lines.append(f"   Action: {rec['action']}")
    
    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python3 governor-self-optimizer.py run [--agent <name>]")
        print("  python3 governor-self-optimizer.py report [--agent <name>]")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "run":
        agent = None
        for i, arg in enumerate(sys.argv[2:], 2):
            if arg == "--agent" and i + 1 < len(sys.argv):
                agent = sys.argv[i + 1]
        
        result = run_optimization_cycle(agent, apply=False)
        report = generate_optimizer_report(agent)
        report_text = format_report_text(report)
        print(report_text)
        return report
    
    elif cmd == "report":
        agent = None
        for i, arg in enumerate(sys.argv[2:], 2):
            if arg == "--agent" and i + 1 < len(sys.argv):
                agent = sys.argv[i + 1]
        
        report = generate_optimizer_report(agent)
        report_text = format_report_text(report)
        print(report_text)
        return report


if __name__ == "__main__":
    main()
