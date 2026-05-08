#!/usr/bin/env python3
"""
规则执行强制器 - Evolution-Rules.md 的执行检查点

功能：
1. 在任务执行前检查是否命中规则
2. 强制执行匹配规则
3. 记录规则违反到 error-patterns.md

用法：
python3 rule_enforcer.py check --task "任务描述" --context "上下文"
python3 rule_enforcer.py report --agent agent-name
"""

import json
import sys
import re
from datetime import datetime
from pathlib import Path

# 规则模式匹配
RULES = {
    "mp.weixin.qq.com": {
        "type": "url_pattern",
        "skill": "wechat-reader",
        "command": "node main.js read",
        "path": "/root/.openclaw/skills/wechat-reader/main.js",
        "description": "微信公众号文章必须用 wechat-reader 技能"
    },
    "github.com": {
        "type": "url_pattern",
        "skill": "github-to-skills",
        "description": "GitHub 相关任务"
    },
    "tavily.ai": {
        "type": "url_pattern",
        "skill": "tavily-search",
        "description": "Tavily 实时搜索"
    }
}

# 资产优先级
ASSET_PRIORITY = ["skill", "api", "script", "browser"]

def check_url_pattern(task: str) -> dict:
    """检查任务是否匹配 URL 模式规则"""
    for pattern, rule in RULES.items():
        if pattern in task:
            return {
                "matched": True,
                "pattern": pattern,
                "rule": rule,
                "action": f"必须使用 {rule['skill']} 技能",
                "command": rule.get("command", ""),
                "path": rule.get("path", "")
            }
    return {"matched": False}

def check_asset_priority(task: str) -> dict:
    """检查是否遵守资产优先级原则"""
    task_lower = task.lower()
    
    # 检查是否直接用了低优先级工具
    if "web_fetch" in task_lower or "browser" in task_lower:
        return {
            "violated": True,
            "issue": "直接使用了低优先级工具 (web_fetch/browser)",
            "suggestion": "应该先检查是否有 skill 可用",
            "priority_violation": True
        }
    
    return {"violated": False, "priority_violation": False}

def check_task_patterns(task: str) -> dict:
    """检查任务类型模式"""
    patterns = {
        "微信文章": (r"微信|公众号|mp\.weixin", "wechat-reader"),
        "技术文档": (r"文档|doc|api\s*文档", "context7"),
        "实时搜索": (r"搜索|search|查询", "tavily-search"),
        "飞书": (r"飞书|feishu", "feishu-*")
    }
    
    for name, (pattern, skill) in patterns.items():
        if re.search(pattern, task, re.IGNORECASE):
            return {
                "matched": True,
                "task_type": name,
                "recommended_skill": skill
            }
    return {"matched": False}

def enforce(task: str, context: str = "") -> dict:
    """执行规则检查"""
    results = {
        "timestamp": datetime.now().isoformat(),
        "task": task,
        "violations": [],
        "recommendations": [],
        "enforced": []
    }
    
    # 1. URL 模式检查
    url_result = check_url_pattern(task)
    if url_result["matched"]:
        results["enforced"].append(url_result)
        results["recommendations"].append({
            "type": "must_use_skill",
            "skill": url_result["rule"]["skill"],
            "command": url_result.get("command", ""),
            "path": url_result.get("path", ""),
            "reason": url_result["rule"]["description"]
        })
    
    # 2. 资产优先级检查
    priority_result = check_asset_priority(task)
    if priority_result["violated"]:
        results["violations"].append(priority_result)
        results["recommendations"].append({
            "type": "priority_violation",
            "issue": priority_result["issue"],
            "suggestion": priority_result["suggestion"]
        })
    
    # 3. 任务模式检查
    pattern_result = check_task_patterns(task)
    if pattern_result["matched"]:
        results["recommendations"].append({
            "type": "task_pattern",
            "task_type": pattern_result["task_type"],
            "recommended_skill": pattern_result["recommended_skill"]
        })
    
    return results

def report_violation(agent: str, violation: dict):
    """报告规则违反到 error-patterns.md"""
    error_file = Path("/root/.openclaw/shared-memory/error-patterns.md")
    
    entry = f"""
### {datetime.now().strftime('%Y-%m-%d %H:%M')} - {agent} 规则违反

**违反类型**: {violation.get('type', 'unknown')}
**问题描述**: {violation.get('issue', violation.get('description', 'N/A'))}
**建议**: {violation.get('suggestion', 'N/A')}

"""
    
    if error_file.exists():
        content = error_file.read_text()
        # 在 "## 已记录的的错误模式" 后插入
        if "## 已记录的的错误模式" in content:
            content = content.replace(
                "## 已记录的的错误模式",
                f"## 已记录的的错误模式{entry}"
            )
            error_file.write_text(content)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 rule_enforcer.py check <task>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "check":
        task = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else ""
        result = enforce(task)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif command == "report":
        agent = sys.argv[2] if len(sys.argv) > 2 else "unknown"
        violation = json.loads(" ".join(sys.argv[3:])) if len(sys.argv) > 3 else {}
        report_violation(agent, violation)
        print("违反已记录")
    
    else:
        print(f"未知命令: {command}")
        sys.exit(1)
