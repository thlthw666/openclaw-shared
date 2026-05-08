#!/usr/bin/env python3
"""
dream-shared.py — 六代理共享 Auto-Dream v2 机制

统一梦境整理入口，支持：
1. 单代理梦境：python3 dream-shared.py --agent tech-explorer-agent
2. 全局梦境：python3 dream-shared.py --all
3. 静默模式：python3 dream-shared.py --agent tech-explorer-agent --silent

设计原则：
- 共享层统一梦境提取逻辑，各代理只需声明参与
- 分层提取：Procedural（程序记忆）+ Index（索引记忆）
- 数据流向：共识进 /root/.openclaw/shared-memory/，私有进各代理 memory-system/
- 静默原则：除非发现严重知识冲突（Conflict）或缺失（Gap），否则保持静默
"""

import argparse
import json
import os
import re
from datetime import datetime, timedelta
from pathlib import Path

SHARED_MEMORY = Path("/root/.openclaw/shared-memory")
BRAIN = Path("/root/.openclaw/brain")
TODAY = datetime.now()

AGENTS = [
    "tech-explorer-agent",
    "general-agent",
    "cognitive-agent",
    "trend-agent",
    "stock-analyst-agent",
    "writer-agent",
]


def get_workspace(agent: str) -> Path:
    """获取代理 workspace 路径"""
    if agent == "general-agent":
        return Path(f"/root/.openclaw/workspace-main")
    return Path(f"/root/.openclaw/workspace-{agent}")


def get_recent_log(agent: str, days: int = 2) -> str:
    """获取最近 N 天的日志内容"""
    workspace = get_workspace(agent)
    memory_dir = workspace / "memory"
    
    if not memory_dir.exists():
        return ""
    
    content = []
    for offset in range(days):
        log_date = (TODAY - timedelta(days=offset)).strftime("%Y-%m-%d")
        log_file = memory_dir / f"{log_date}.md"
        if log_file.exists():
            content.append(f"## {log_date}\n")
            content.append(log_file.read_text(encoding="utf-8"))
            content.append("\n")
    
    return "\n".join(content)


def check_dream_status(agent: str) -> bool:
    """检查今日是否已执行过梦境整理"""
    workspace = get_workspace(agent)
    dream_log = workspace / "memory/dream-log.md"
    
    if not dream_log.exists():
        return False
    
    try:
        content = dream_log.read_text(encoding="utf-8")
        today_str = TODAY.strftime("%Y-%m-%d")
        return today_str in content
    except:
        return False


def extract_closed_loops(content: str) -> dict:
    """
    提取任务闭环链条：goal -> criteria -> delivery -> verification
    
    返回格式：
    {
        "procedural": [
            {
                "title": "任务标题",
                "condition": "触发条件",
                "recipe": "执行步骤",
                "verification": "验收标准",
                "scope": "shared" | "local"
            }
        ],
        "index": [
            {
                "title": "实体名称",
                "type": "url" | "file_token" | "entity_id",
                "value": "具体值",
                "scope": "shared" | "local"
            }
        ]
    }
    """
    result = {"procedural": [], "index": []}
    
    # 简化版提取逻辑（实际应使用 LLM 或更复杂的 NLP）
    lines = content.split('\n')
    
    # 提取 URL
    url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
    for line in lines:
        urls = re.findall(url_pattern, line)
        for url in urls:
            # 判断是否为共享资源
            scope = "shared" if any(x in url for x in ["feishu.cn", "github.com", "docs."]) else "local"
            result["index"].append({
                "title": f"URL: {url[:50]}...",
                "type": "url",
                "value": url,
                "scope": scope
            })
    
    # 提取文件 token（飞书文档）
    token_pattern = r'(doc_token|file_token|app_token|table_id)[:\s=]+([a-zA-Z0-9_-]+)'
    for line in lines:
        tokens = re.findall(token_pattern, line)
        for token_type, token_value in tokens:
            result["index"].append({
                "title": f"{token_type}: {token_value}",
                "type": "file_token",
                "value": f"{token_type}={token_value}",
                "scope": "shared"
            })
    
    # 提取任务闭环（简化版：查找包含 goal/criteria/delivery 的段落）
    current_task = None
    for i, line in enumerate(lines):
        if "goal:" in line.lower() or "目标:" in line:
            current_task = {"title": line.strip(), "lines": [line]}
        elif current_task and any(kw in line.lower() for kw in ["criteria", "delivery", "验收", "交付"]):
            current_task["lines"].append(line)
        elif current_task and (line.strip() == "" or line.startswith("#")):
            # 任务段落结束
            if len(current_task["lines"]) >= 3:  # 至少包含 goal + criteria + delivery
                task_text = "\n".join(current_task["lines"])
                # 判断是否为共享 SOP
                scope = "shared" if any(kw in task_text for kw in ["所有代理", "共享", "通用"]) else "local"
                result["procedural"].append({
                    "title": current_task["title"][:100],
                    "condition": "待提取",
                    "recipe": task_text,
                    "verification": "待提取",
                    "scope": scope
                })
            current_task = None
    
    return result


def update_memory_files(agent: str, extracted: dict, silent: bool = False):
    """更新记忆文件"""
    workspace = get_workspace(agent)
    memory_system = workspace / "memory-system"
    memory_system.mkdir(exist_ok=True)
    
    # 更新 Procedural Memory（程序记忆）
    if extracted["procedural"]:
        for item in extracted["procedural"]:
            if item["scope"] == "shared":
                target = SHARED_MEMORY / "procedural-memory.md"
            else:
                target = memory_system / "procedural-memory.md"
            
            target.parent.mkdir(parents=True, exist_ok=True)
            
            # 追加写入（去重）
            existing = target.read_text(encoding="utf-8") if target.exists() else ""
            if item["title"] not in existing:
                with target.open("a", encoding="utf-8") as f:
                    f.write(f"\n## {item['title']}\n")
                    f.write(f"- **条件**: {item['condition']}\n")
                    f.write(f"- **步骤**:\n{item['recipe']}\n")
                    f.write(f"- **验收**: {item['verification']}\n")
                    f.write(f"- **记录时间**: {TODAY.strftime('%Y-%m-%d %H:%M')}\n")
                    f.write(f"- **来源代理**: {agent}\n\n")
    
    # 更新 Index Memory（索引记忆）
    if extracted["index"]:
        for item in extracted["index"]:
            if item["scope"] == "shared":
                target = SHARED_MEMORY / "index-memory.md"
            else:
                target = memory_system / "index-memory.md"
            
            target.parent.mkdir(parents=True, exist_ok=True)
            
            # 追加写入（去重）
            existing = target.read_text(encoding="utf-8") if target.exists() else ""
            if item["value"] not in existing:
                with target.open("a", encoding="utf-8") as f:
                    f.write(f"\n## {item['title']}\n")
                    f.write(f"- **类型**: {item['type']}\n")
                    f.write(f"- **值**: {item['value']}\n")
                    f.write(f"- **记录时间**: {TODAY.strftime('%Y-%m-%d %H:%M')}\n")
                    f.write(f"- **来源代理**: {agent}\n\n")
    
    # 更新 dream-log.md
    dream_log = workspace / "memory/dream-log.md"
    dream_log.parent.mkdir(parents=True, exist_ok=True)
    
    with dream_log.open("a", encoding="utf-8") as f:
        f.write(f"\n## {TODAY.strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"- 提取 Procedural: {len(extracted['procedural'])} 条\n")
        f.write(f"- 提取 Index: {len(extracted['index'])} 条\n")
        f.write(f"- 共享层: {sum(1 for x in extracted['procedural'] if x['scope'] == 'shared')} 条 Procedural + {sum(1 for x in extracted['index'] if x['scope'] == 'shared')} 条 Index\n")
        f.write(f"- 本地层: {sum(1 for x in extracted['procedural'] if x['scope'] == 'local')} 条 Procedural + {sum(1 for x in extracted['index'] if x['scope'] == 'local')} 条 Index\n")
    
    if not silent:
        print(f"✅ {agent} 梦境整理完成")
        print(f"   - Procedural: {len(extracted['procedural'])} 条")
        print(f"   - Index: {len(extracted['index'])} 条")


def dream_agent(agent: str, silent: bool = False, force: bool = False):
    """执行单个代理的梦境整理"""
    
    # 检查今日是否已执行
    if not force and check_dream_status(agent):
        if not silent:
            print(f"⏭️  {agent} 今日已执行梦境整理，跳过")
        return
    
    # 获取最近日志
    content = get_recent_log(agent, days=2)
    if not content:
        if not silent:
            print(f"⚠️  {agent} 无最近日志，跳过")
        return
    
    # 提取闭环链条
    extracted = extract_closed_loops(content)
    
    # 更新记忆文件
    update_memory_files(agent, extracted, silent)


def main():
    parser = argparse.ArgumentParser(description="六代理共享 Auto-Dream v2 机制")
    parser.add_argument("--agent", type=str, help="执行单个代理的梦境整理")
    parser.add_argument("--all", action="store_true", help="执行所有代理的梦境整理")
    parser.add_argument("--silent", action="store_true", help="静默模式（除非发现冲突/缺失）")
    parser.add_argument("--force", action="store_true", help="强制执行（忽略今日已执行检查）")
    args = parser.parse_args()
    
    if not args.agent and not args.all:
        parser.print_help()
        return
    
    if args.all:
        for agent in AGENTS:
            dream_agent(agent, args.silent, args.force)
    elif args.agent:
        dream_agent(args.agent, args.silent, args.force)


if __name__ == "__main__":
    main()
