#!/usr/bin/env python3
"""
MemOS Local 故障快照采集器
在记忆系统失败时自动采集日志和状态,便于事后分析

功能:
1. 采集 Gateway 日志最近 100 行
2. 采集 MemOS Local 数据库状态
3. 采集上下文使用率
4. 采集熔断器状态
5. 保存到时间戳命名的快照文件

使用:
  python3 memos_incident_snapshot.py
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# 配置
SNAPSHOT_DIR = Path("/root/.openclaw/shared-memory/memory/incident-snapshots")
GATEWAY_LOG = Path("/root/.openclaw/logs/gateway.log")
MEMOS_DB = Path("/root/.openclaw/shared-memory/memory/memos-local.db")


def run_command(cmd, timeout=5):
    """执行命令并返回输出"""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return result.stdout
    except Exception as e:
        return f"❌ 命令执行失败: {e}"


def collect_snapshot():
    """采集故障快照"""
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    snapshot_file = SNAPSHOT_DIR / f"snapshot-{timestamp}.json"

    snapshot = {
        "timestamp": timestamp,
        "gateway_log_tail": None,
        "memos_db_status": None,
        "context_usage": None,
        "circuit_breaker_status": None,
    }

    # 1. 采集 Gateway 日志最近 100 行
    if GATEWAY_LOG.exists():
        try:
            with open(GATEWAY_LOG) as f:
                lines = f.readlines()
                snapshot["gateway_log_tail"] = "".join(lines[-100:])
        except Exception as e:
            snapshot["gateway_log_tail"] = f"❌ 读取失败: {e}"
    else:
        snapshot["gateway_log_tail"] = "❌ 日志文件不存在"

    # 2. 采集 MemOS Local 数据库状态
    if MEMOS_DB.exists():
        snapshot["memos_db_status"] = run_command(
            f"sqlite3 {MEMOS_DB} 'SELECT COUNT(*) as total_chunks FROM chunks; SELECT COUNT(*) as total_memories FROM memories;'"
        )
    else:
        snapshot["memos_db_status"] = "❌ 数据库文件不存在"

    # 3. 采集上下文使用率 (通过 session_status)
    # 注意: 这里无法直接调用 session_status 工具,只能记录当前时间
    snapshot["context_usage"] = "需要通过 session_status 工具查询"

    # 4. 采集熔断器状态
    circuit_breaker_script = Path(__file__).parent / "memos_circuit_breaker.py"
    if circuit_breaker_script.exists():
        snapshot["circuit_breaker_status"] = run_command(
            f"{sys.executable} {circuit_breaker_script} status"
        )
    else:
        snapshot["circuit_breaker_status"] = "❌ 熔断器脚本不存在"

    # 保存快照
    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    with open(snapshot_file, "w") as f:
        json.dump(snapshot, f, indent=2, ensure_ascii=False)

    print(f"✅ 故障快照已保存: {snapshot_file}")
    return snapshot_file


def main():
    try:
        snapshot_file = collect_snapshot()
        print(f"📸 快照文件: {snapshot_file}")
    except Exception as e:
        print(f"❌ 快照采集失败: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
