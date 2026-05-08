#!/usr/bin/env python3
"""
Capability Index 同步脚本

功能：
1. 扫描六代理的 workspace_skills / shared_skills / extension_skills
2. 更新 capability-index.json
3. 验证 Skill Policy 规则是否存在于所有 AGENTS.md

使用方式：
    python3 /root/.openclaw/shared-memory/scripts/sync_capability_index.py
"""

import json
import os
from pathlib import Path

SKILL_POLICY_BLOCK = '''
### Skill Policy（技能优先查询）
**核心原则**：执行非纯文本任务前，先查有没有现成 Skill。

**规则**：
```
If the task is not a direct text-only answer,
first check whether an installed skill can handle it.
Use skill_search before falling back to generic tools or custom code.
Explicit slash skill invocation still has highest priority.
```

**执行顺序**：
1. 用户输入
2. 判断是否需要 Skill（模糊查询、工具调用、脚本执行、自动化任务）
3. 调用 `python3 /root/.openclaw/scripts/skill_search.py "<意图>"` 查询 Skill
4. 命中 → 使用 Skill
5. 未命中 → 回退到通用工具

**参考**：`/root/.openclaw/skills/skill-graph-auditor/references/skill-search-mechanism.md`
'''

def scan_skills(base_dir):
    """扫描技能目录"""
    skills = []
    if not base_dir.exists():
        return skills
    
    for skill_dir in base_dir.iterdir():
        if skill_dir.is_dir() and (skill_dir / "SKILL.md").exists():
            skills.append(skill_dir.name)
    
    return sorted(skills)

def scan_agent(agent_name):
    """扫描单个代理的能力"""
    workspace = Path(f"/root/.openclaw/workspace-{agent_name}")
    
    # 读取 SOUL.md 描述
    soul_path = workspace / "SOUL.md"
    soul_desc = ""
    if soul_path.exists():
        with open(soul_path) as f:
            for line in f:
                if line.strip() and not line.startswith('#') and not line.startswith('_'):
                    soul_desc = line.strip()
                    break
    
    # 扫描 workspace 专属技能
    workspace_skills = scan_skills(workspace / "skills")
    
    # 扫描中心技能（所有代理共享）
    center_skills = scan_skills(Path("/root/.openclaw/skills"))
    
    # 确保 skill-wiki-evolver 在列表中（全局共享技能）
    if "skill-wiki-evolver" not in center_skills:
        center_skills.append("skill-wiki-evolver")
        center_skills.sort()
    
    # 扫描扩展技能（openclaw-lark）
    extension_skills = scan_skills(Path("/root/.openclaw/extensions/openclaw-lark/skills"))
    
    # 工具列表
    tools = [
        "read", "write", "edit", "exec", "process",
        "web_search", "web_fetch", "browser",
        "memory_search", "memory_get", "memory_timeline",
        "sessions_spawn", "sessions_send", "sessions_list",
        "feishu_*", "message"
    ]
    
    return {
        "agent_id": agent_name,
        "description": soul_desc or f"{agent_name} agent",
        "workspace_skills": workspace_skills,
        "shared_skills": center_skills,  # 不限制数量,确保全局共享技能都被包含
        "extension_skills": extension_skills,
        "tools": tools,
        "last_updated": "2026-05-01T10:40:00+08:00"
    }

def sync_skill_policy():
    """同步 Skill Policy 到所有 AGENTS.md"""
    agents = [
        "general-agent",
        "trend-agent",
        "stock-analyst-agent",
        "writer-agent",
        "cognitive-agent",
        "tech-explorer-agent"
    ]
    
    updated = []
    
    for agent in agents:
        agents_md = Path(f"/root/.openclaw/workspace-{agent}/AGENTS.md")
        if not agents_md.exists():
            continue
        
        with open(agents_md, 'r') as f:
            content = f.read()
        
        # 检查是否已有 Skill Policy
        if "Skill Policy" in content:
            continue
        
        # 查找 WAL 协议和记忆管道之间的位置
        lines = content.split('\n')
        insert_idx = None
        
        for i, line in enumerate(lines):
            if '记忆管道' in line or '记忆管道协议' in line:
                insert_idx = i
                break
        
        if insert_idx is None:
            # 尝试在 WAL 协议后插入
            for i, line in enumerate(lines):
                if 'WAL 协议' in line:
                    insert_idx = i + 1
                    break
        
        if insert_idx:
            lines.insert(insert_idx, SKILL_POLICY_BLOCK)
            with open(agents_md, 'w') as f:
                f.write('\n'.join(lines))
            updated.append(agent)
    
    return updated

def main():
    print("=" * 60)
    print("Capability Index 同步")
    print("=" * 60)
    
    agents = [
        "general-agent",
        "trend-agent",
        "stock-analyst-agent",
        "writer-agent",
        "cognitive-agent",
        "tech-explorer-agent"
    ]
    
    index = {
        "version": "1.2.0",
        "generated_at": "2026-05-01T10:40:00+08:00",
        "agents": {}
    }
    
    print("\n📊 扫描技能...")
    for agent in agents:
        print(f"  扫描 {agent}...")
        index["agents"][agent] = scan_agent(agent)
    
    # 写入文件
    output_path = "/root/.openclaw/shared-memory/capability-index.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Capability Index 已更新: {output_path}")
    
    # 统计
    total_workspace = sum(len(a['workspace_skills']) for a in index['agents'].values())
    total_shared = len(index['agents']['general-agent']['shared_skills'])
    total_extension = len(index['agents']['general-agent']['extension_skills'])
    
    print(f"   版本: {index['version']}")
    print(f"   Workspace 技能: {total_workspace}")
    print(f"   共享技能: {total_shared}")
    print(f"   扩展技能: {total_extension}")
    
    # 同步 Skill Policy
    print("\n📝 同步 Skill Policy...")
    updated = sync_skill_policy()
    if updated:
        print(f"   已同步: {', '.join(updated)}")
    else:
        print("   无需同步（已存在）")

if __name__ == "__main__":
    main()
