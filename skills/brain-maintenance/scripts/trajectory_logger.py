#!/usr/bin/env python3
"""
trajectory_logger.py — 执行轨迹记录器（Hermes Trajectory 机制实现）

记录每一次工具调用的 Action + Observation，供 skill-evolution-manager 复盘用。

日志格式（JSONL）：
{
  "ts": "2026-04-14T09:30:00+08:00",
  "agent": "tech-explorer-agent",
  "session": "session-key",
  "action": "exec",
  "params": {"command": "...", ...},
  "observation": "成功: 输出了 XYZ",
  "error": null,
  "duration_ms": 1234,
  "success": true,
  "task_id": "可选的任务标识"
}

所有 agent 共用同一目录：/root/.openclaw/brain/.trajectories/
"""

import json
import os
import sys
import re
from datetime import datetime, date
from pathlib import Path
from functools import wraps
from typing import Any, Callable, Optional

BRAIN = Path("/root/.openclaw/brain")
TRAJ_DIR = BRAIN / ".trajectories"
TRAJ_DIR.mkdir(parents=True, exist_ok=True)


def today_file() -> Path:
    return TRAJ_DIR / f"{date.today().isoformat()}.jsonl"


def log_entry(
    action: str,
    params: dict,
    observation: str,
    error: Optional[str] = None,
    duration_ms: int = 0,
    success: bool = True,
    agent: str = None,
    session: str = None,
    task_id: str = None,
) -> dict:
    """构造一条轨迹记录"""
    return {
        "ts": datetime.now().isoformat(),
        "agent": agent or os.environ.get("OPENCLAW_AGENT_ID", "unknown"),
        "session": session or os.environ.get("OPENCLAW_SESSION_KEY", "unknown"),
        "action": action,
        "params": _sanitize_params(params),
        "observation": observation,
        "error": error,
        "duration_ms": duration_ms,
        "success": success,
        "task_id": task_id,
    }


def _sanitize_params(params: dict) -> dict:
    """脱敏参数：移除敏感字段"""
    sensitive = {"token", "key", "secret", "password", "authorization", "api_key"}
    result = {}
    for k, v in params.items():
        k_lower = k.lower()
        if any(s in k_lower for s in sensitive):
            result[k] = "[REDACTED]"
        elif isinstance(v, str) and len(v) > 500:
            result[k] = v[:500] + "...[truncated]"
        else:
            result[k] = v
    return result


def write(entry: dict):
    """追加写入今日的 trajectory 日志"""
    line = json.dumps(entry, ensure_ascii=False)
    with open(today_file(), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def log(
    action: str,
    params: dict,
    observation: str = "",
    error: Optional[str] = None,
    duration_ms: int = 0,
    success: bool = True,
    task_id: str = None,
):
    """
    主要入口函数。agents 调用这个记录轨迹。

    用法示例:
        from trajectory_logger import log
        log(
            action="exec",
            params={"command": "ls -la"},
            observation="返回了 /root 目录的 12 个文件",
            duration_ms=45,
            success=True,
        )
    """
    entry = log_entry(
        action=action,
        params=params,
        observation=observation,
        error=error,
        duration_ms=duration_ms,
        success=success,
        task_id=task_id,
    )
    write(entry)
    return entry


def timed_log(action: str, params: dict, task_id: str = None) -> Callable:
    """
    装饰器：自动记录执行时间和成功/失败状态。

    用法示例:
        @timed_log("exec", params=lambda: {"command": "ls"})
        def run_ls():
            return os.popen("ls").read()
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            start = datetime.now()
            error_msg = None
            result = None
            try:
                result = func(*args, **kwargs)
                observation = f"成功: {str(result)[:200]}"
                success = True
            except Exception as e:
                error_msg = str(e)[:300]
                observation = f"失败: {error_msg}"
                success = False
                result = None
            duration_ms = int((datetime.now() - start).total_seconds() * 1000)
            log(
                action=action,
                params=params(*args, **kwargs) if callable(params) else params,
                observation=observation,
                error=error_msg,
                duration_ms=duration_ms,
                success=success,
                task_id=task_id,
            )
            return result
        return wrapper
    return decorator


def query(
    agent: str = None,
    action: str = None,
    date_start: str = None,
    date_end: str = None,
    success_only: bool = False,
    error_only: bool = False,
    limit: int = 100,
) -> list[dict]:
    """
    查询 trajectory 日志。

    用法:
        entries = query(agent="tech-explorer-agent", action="exec", limit=50)
        errors = query(error_only=True, limit=20)
    """
    results = []
    files = sorted(TRAJ_DIR.glob("*.jsonl"), reverse=True)

    for f in files:
        if date_start and f.stem < date_start:
            continue
        if date_end and f.stem > date_end:
            continue
        try:
            for line in open(f, encoding="utf-8"):
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue

                if agent and entry.get("agent") != agent:
                    continue
                if action and entry.get("action") != action:
                    continue
                if success_only and not entry.get("success"):
                    continue
                if error_only and not entry.get("error"):
                    continue

                results.append(entry)
                if len(results) >= limit:
                    return results
        except Exception:
            continue

    return results


def summarize_recent(days: int = 3) -> dict:
    """生成最近 N 天的轨迹摘要（供 skill-evolution-manager 复盘用）"""
    entries = query(date_start=(datetime.now().replace(hour=0, minute=0, second=0) - (days - 1) * __import__('datetime').timedelta(days=days-1)).date().isoformat(), limit=500)
    total = len(entries)
    success = sum(1 for e in entries if e.get("success"))
    errors = [e for e in entries if e.get("error")]

    by_action = {}
    for e in entries:
        a = e.get("action", "unknown")
        by_action[a] = by_action.get(a, 0) + 1

    by_agent = {}
    for e in entries:
        a = e.get("agent", "unknown")
        by_agent[a] = by_agent.get(a, 0) + 1

    return {
        "period_days": days,
        "total_calls": total,
        "success_count": success,
        "error_count": len(errors),
        "success_rate": round(success / total * 100, 1) if total > 0 else 0,
        "by_action": by_action,
        "by_agent": by_agent,
        "recent_errors": errors[-10:],  # 最近10个错误
    }


if __name__ == "__main__":
    # 测试写入
    log("test", {"foo": "bar"}, "测试轨迹写入", duration_ms=5, success=True)
    print(f"✅ 写入测试成功: {today_file()}")

    # 显示摘要
    summary = summarize_recent(days=1)
    print(f"\n📊 今日轨迹摘要:")
    print(f"   总调用: {summary['total_calls']}")
    print(f"   成功率: {summary['success_rate']}%")
    print(f"   按 agent: {summary['by_agent']}")
    print(f"   按 action: {summary['by_action']}")
