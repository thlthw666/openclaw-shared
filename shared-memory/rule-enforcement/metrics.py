#!/usr/bin/env python3
"""
规则遵循率追踪器

功能：
1. 追踪各代理的规则遵循率
2. 生成每周/每日报告
3. 识别高频违反模式

指标：
- rule_violation_count: 规则违反次数
- rule_compliance_rate: 遵循率
- most_violated_rule: 最常违反的规则
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

METRICS_FILE = "/root/.openclaw/shared-memory/rule-enforcement/metrics.json"

def load_metrics() -> dict:
    """加载指标数据"""
    if Path(METRICS_FILE).exists():
        return json.loads(Path(METRICS_FILE).read_text())
    return {
        "total_checks": 0,
        "total_violations": 0,
        "by_agent": defaultdict(lambda: {"checks": 0, "violations": 0}),
        "by_rule_type": defaultdict(int),
        "last_updated": None
    }

def save_metrics(metrics: dict):
    """保存指标数据"""
    metrics["last_updated"] = datetime.now().isoformat()
    Path(METRICS_FILE).write_text(json.dumps(metrics, ensure_ascii=False, indent=2))

def record_check(agent: str, violated: bool, rule_type: str = None):
    """记录一次检查"""
    metrics = load_metrics()
    metrics["total_checks"] += 1
    
    agent_metrics = metrics["by_agent"][agent]
    agent_metrics["checks"] += 1
    
    if violated:
        metrics["total_violations"] += 1
        agent_metrics["violations"] += 1
        if rule_type:
            metrics["by_rule_type"][rule_type] += 1
    
    save_metrics(metrics)

def get_compliance_rate(agent: str = None) -> float:
    """获取遵循率"""
    metrics = load_metrics()
    
    if agent:
        agent_metrics = metrics["by_agent"].get(agent, {"checks": 0, "violations": 0})
        checks = agent_metrics["checks"]
        violations = agent_metrics["violations"]
    else:
        checks = metrics["total_checks"]
        violations = metrics["total_violations"]
    
    if checks == 0:
        return 100.0  # 还没有检查，默认100%
    
    return ((checks - violations) / checks) * 100

def get_report() -> dict:
    """生成报告"""
    metrics = load_metrics()
    
    report = {
        "generated_at": datetime.now().isoformat(),
        "overall_compliance_rate": get_compliance_rate(),
        "total_checks": metrics["total_checks"],
        "total_violations": metrics["total_violations"],
        "by_agent": {}
    }
    
    for agent, agent_metrics in metrics["by_agent"].items():
        rate = get_compliance_rate(agent)
        report["by_agent"][agent] = {
            "checks": agent_metrics["checks"],
            "violations": agent_metrics["violations"],
            "compliance_rate": round(rate, 2)
        }
    
    # 最常违反的规则
    if metrics["by_rule_type"]:
        most_violated = max(metrics["by_rule_type"].items(), key=lambda x: x[1])
        report["most_violated_rule"] = {
            "rule": most_violated[0],
            "count": most_violated[1]
        }
    
    return report

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "report":
            report = get_report()
            print(json.dumps(report, ensure_ascii=False, indent=2))
        
        elif command == "rate":
            agent = sys.argv[2] if len(sys.argv) > 2 else None
            rate = get_compliance_rate(agent)
            print(f"遵循率: {rate:.2f}%")
        
        elif command == "record":
            if len(sys.argv) < 4:
                print("用法: python3 metrics.py record <agent> <violated> [rule_type]")
                sys.exit(1)
            agent = sys.argv[2]
            violated = sys.argv[3].lower() == "true"
            rule_type = sys.argv[4] if len(sys.argv) > 4 else None
            record_check(agent, violated, rule_type)
            print(f"已记录: {agent}, violated={violated}")
    
    else:
        print("用法: python3 metrics.py [report|rate|record]")
