#!/usr/bin/env python3
"""
generate_startup_context.py
为所有6个代理生成 memory/startup-context.md（热层启动上下文）
每次启动只读这个文件，不再全量读 MEMORY.md
"""
import os
import json
from datetime import datetime

AGENTS = [
    "trend-agent",
    "cognitive-agent",
    "general-agent",
    "stock-analyst-agent",
    "tech-explorer-agent",
    "writer-agent",
]

NOW = datetime.now().strftime("%Y-%m-%d %H:%M %Z")

TEMPLATE = """# startup-context.md
> 自动生成 · 每次启动优先读取 · 不要直接编辑，用则更新

## 基础信息
- **Agent**: {agent_name}
- **生成时间**: {now}
- **心跳状态文件**: {heartbeat_file}
- **会话状态文件**: {session_file}

## 心跳 / 调度状态
{heartbeat_block}

## 当前任务（在跑 / 暂停）
{task_block}

## 最新活跃POLICY / DEC（最近3条）
{policy_block}

## 待办事项
{todo_block}

## 最近的观察与纠正（最近2条）
{observations_block}

## 备注
{notes}
"""

def read_file(path, limit=500):
    try:
        with open(path) as f:
            content = f.read()[:limit]
        return content.strip() or "(空)"
    except FileNotFoundError:
        return "(文件不存在)"
    except Exception as e:
        return f"(读取失败: {e})"

def load_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return None

def extract_task_block(agent):
    """从 SESSION-STATE.md 提取当前任务"""
    session_file = f"/root/.openclaw/workspace-{agent}/SESSION-STATE.md"
    content = read_file(session_file, 800)
    # 提取当前任务部分
    lines = content.split('\n')
    task_lines = []
    in_task = False
    for line in lines:
        if any(k in line for k in ["当前任务", "## 当前目标", "## 当前断点", "Progress Snapshot"]):
            in_task = True
        if in_task:
            task_lines.append(line)
            if len(task_lines) > 30:
                break
    return '\n'.join(task_lines) if task_lines else "(无当前任务)"

def extract_heartbeat_block(agent):
    """从 heartbeat-state.json 提取状态"""
    hb_file = f"/root/.openclaw/workspace-{agent}/memory/heartbeat-state.json"
    hb = load_json(hb_file)
    if not hb:
        return "(无心跳状态)"
    date = hb.get("date", "?")
    runs = hb.get("runs", 0)
    mode = hb.get("mode", "?")
    last_slot = hb.get("lastNotifiedSlot", "?")
    note = hb.get("watchdogNote", "")
    return f"- date: {date} | runs: {runs} | mode: {mode} | lastSlot: {last_slot}\n- note: {note}"

def extract_recent_policy(memory_md_content):
    """从 MEMORY.md 提取最近3条 POLICY"""
    lines = memory_md_content.split('\n')
    policies = []
    current = []
    for line in lines:
        if line.startswith('**POLICY') or line.startswith('### POLICY'):
            if current:
                policies.append('\n'.join(current[:3]))
            current = [line]
        elif line.startswith('**DEC') or line.startswith('### DEC'):
            if current:
                policies.append('\n'.join(current[:3]))
            current = [line]
        elif current and len(current) < 4:
            current.append(line)
    if current:
        policies.append('\n'.join(current[:3]))
    return '\n---\n'.join(policies[-3:]) if policies else "(无近期POLICY)"

def extract_todo(memory_md_content):
    """从 MEMORY.md 提取待办事项"""
    lines = memory_md_content.split('\n')
    todos = []
    for line in lines:
        if '- [ ]' in line or '## 待跟进' in line or '## 待办' in line:
            todos.append(line.strip())
            if len(todos) >= 5:
                break
    return '\n'.join(todos) if todos else "(无显式待办)"

def extract_recent_observations(agent):
    """从 Observations.md 或 memory 文件提取最近观察"""
    obs_file = f"/root/.openclaw/workspace-{agent}/memory-system/Observations.md"
    content = read_file(obs_file, 600)
    lines = content.split('\n')
    obs_lines = []
    for line in lines:
        if line.startswith('### O-') or line.startswith('## O-'):
            obs_lines.append(line)
            if len(obs_lines) >= 4:
                break
        elif obs_lines and len(obs_lines) < 6:
            obs_lines.append(line)
    return '\n'.join(obs_lines[-6:]) if obs_lines else "(无近期观察)"

def main():
    for agent in AGENTS:
        ws = f"/root/.openclaw/workspace-{agent}"
        memory_md = read_file(f"{ws}/MEMORY.md", 4000)

        ctx = TEMPLATE.format(
            agent_name=agent,
            now=NOW,
            heartbeat_file=f"memory/heartbeat-state.json" if os.path.exists(f"{ws}/memory/heartbeat-state.json") else "(无)",
            session_file="SESSION-STATE.md",
            heartbeat_block=extract_heartbeat_block(agent),
            task_block=extract_task_block(agent),
            policy_block=extract_recent_policy(memory_md),
            todo_block=extract_todo(memory_md),
            observations_block=extract_recent_observations(agent),
            notes=f"上次更新: {NOW}",
        )

        out_path = f"{ws}/memory/startup-context.md"
        with open(out_path, 'w') as f:
            f.write(ctx)
        print(f"✅ {agent}: {out_path} ({len(ctx)} bytes)")

if __name__ == "__main__":
    main()
