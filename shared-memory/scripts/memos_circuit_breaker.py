#!/usr/bin/env python3
"""
MemOS Local Circuit Breaker (熔断器)
防止记忆注入导致上下文崩溃的核心防护机制

功能:
1. 连续失败检测: 记录 filterRelevant 失败次数
2. 自动熔断: 连续 3 次失败 → 熔断 10 分钟
3. 探测恢复: 熔断期间每 2 分钟尝试一次探测
4. 故障快照: 失败时自动采集日志和状态

使用:
  python3 memos_circuit_breaker.py check          # 检查熔断状态 (exit 0=正常, 1=熔断中)
  python3 memos_circuit_breaker.py record_success # 记录成功
  python3 memos_circuit_breaker.py record_failure # 记录失败
  python3 memos_circuit_breaker.py reset          # 手动重置
  python3 memos_circuit_breaker.py status         # 查看详细状态
"""

import json
import sys
import time
from pathlib import Path
from datetime import datetime, timedelta

# 配置
STATE_FILE = Path("/root/.openclaw/shared-memory/memory/memos-circuit-breaker.json")
FAILURE_THRESHOLD = 3  # 连续失败阈值
CIRCUIT_OPEN_DURATION = 600  # 熔断持续时间 (秒, 10分钟)
PROBE_INTERVAL = 120  # 探测间隔 (秒, 2分钟)

# 熔断器状态
STATE_CLOSED = "closed"  # 正常
STATE_OPEN = "open"  # 熔断中
STATE_HALF_OPEN = "half_open"  # 探测中


def load_state():
    """加载熔断器状态"""
    if not STATE_FILE.exists():
        return {
            "state": STATE_CLOSED,
            "failure_count": 0,
            "last_failure_time": None,
            "circuit_open_time": None,
            "last_probe_time": None,
            "total_failures": 0,
            "total_successes": 0,
        }
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except Exception as e:
        print(f"⚠️ 加载状态失败: {e}", file=sys.stderr)
        return load_state.__defaults__[0]


def save_state(state):
    """保存熔断器状态"""
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def check():
    """检查熔断器状态"""
    state = load_state()
    now = time.time()

    if state["state"] == STATE_CLOSED:
        # 正常状态
        print("✅ 记忆系统正常")
        return 0

    elif state["state"] == STATE_OPEN:
        # 熔断中,检查是否可以进入探测状态
        circuit_open_time = state["circuit_open_time"]
        if now - circuit_open_time >= CIRCUIT_OPEN_DURATION:
            # 熔断时间到,进入探测状态
            state["state"] = STATE_HALF_OPEN
            state["last_probe_time"] = now
            save_state(state)
            print("🔍 记忆系统进入探测状态")
            return 0
        else:
            # 仍在熔断期
            remaining = int(CIRCUIT_OPEN_DURATION - (now - circuit_open_time))
            print(f"⛔ 记忆系统已熔断,剩余 {remaining} 秒")
            return 1

    elif state["state"] == STATE_HALF_OPEN:
        # 探测中,检查是否需要再次探测
        last_probe_time = state["last_probe_time"]
        if now - last_probe_time >= PROBE_INTERVAL:
            # 允许探测
            state["last_probe_time"] = now
            save_state(state)
            print("🔍 记忆系统探测中")
            return 0
        else:
            # 探测间隔未到
            remaining = int(PROBE_INTERVAL - (now - last_probe_time))
            print(f"⏳ 记忆系统探测中,下次探测 {remaining} 秒后")
            return 1

    return 1


def record_success():
    """记录成功"""
    state = load_state()
    state["failure_count"] = 0
    state["total_successes"] += 1

    if state["state"] == STATE_HALF_OPEN:
        # 探测成功,恢复正常
        state["state"] = STATE_CLOSED
        state["circuit_open_time"] = None
        state["last_probe_time"] = None
        print("✅ 记忆系统恢复正常")
    else:
        print("✅ 记忆调用成功")

    save_state(state)


def record_failure():
    """记录失败"""
    state = load_state()
    now = time.time()
    state["failure_count"] += 1
    state["total_failures"] += 1
    state["last_failure_time"] = now

    if state["state"] == STATE_HALF_OPEN:
        # 探测失败,重新熔断
        state["state"] = STATE_OPEN
        state["circuit_open_time"] = now
        state["failure_count"] = FAILURE_THRESHOLD
        print(f"⛔ 记忆系统探测失败,重新熔断 {CIRCUIT_OPEN_DURATION} 秒")
    elif state["failure_count"] >= FAILURE_THRESHOLD:
        # 连续失败达到阈值,触发熔断
        state["state"] = STATE_OPEN
        state["circuit_open_time"] = now
        print(f"⛔ 记忆系统连续失败 {state['failure_count']} 次,触发熔断 {CIRCUIT_OPEN_DURATION} 秒")

        # 调用故障快照脚本
        try:
            import subprocess
            snapshot_script = Path(__file__).parent / "memos_incident_snapshot.py"
            if snapshot_script.exists():
                subprocess.run([sys.executable, str(snapshot_script)], check=False)
        except Exception as e:
            print(f"⚠️ 故障快照失败: {e}", file=sys.stderr)
    else:
        print(f"⚠️ 记忆调用失败 ({state['failure_count']}/{FAILURE_THRESHOLD})")

    save_state(state)


def reset():
    """手动重置熔断器"""
    state = {
        "state": STATE_CLOSED,
        "failure_count": 0,
        "last_failure_time": None,
        "circuit_open_time": None,
        "last_probe_time": None,
        "total_failures": 0,
        "total_successes": 0,
    }
    save_state(state)
    print("✅ 熔断器已重置")


def status():
    """查看详细状态"""
    state = load_state()
    print("=== MemOS Local 熔断器状态 ===")
    print(f"状态: {state['state']}")
    print(f"连续失败次数: {state['failure_count']}/{FAILURE_THRESHOLD}")
    print(f"总失败次数: {state['total_failures']}")
    print(f"总成功次数: {state['total_successes']}")

    if state["last_failure_time"]:
        last_failure = datetime.fromtimestamp(state["last_failure_time"])
        print(f"最后失败时间: {last_failure.strftime('%Y-%m-%d %H:%M:%S')}")

    if state["circuit_open_time"]:
        circuit_open = datetime.fromtimestamp(state["circuit_open_time"])
        print(f"熔断开始时间: {circuit_open.strftime('%Y-%m-%d %H:%M:%S')}")
        remaining = int(CIRCUIT_OPEN_DURATION - (time.time() - state["circuit_open_time"]))
        if remaining > 0:
            print(f"剩余熔断时间: {remaining} 秒")

    if state["last_probe_time"]:
        last_probe = datetime.fromtimestamp(state["last_probe_time"])
        print(f"最后探测时间: {last_probe.strftime('%Y-%m-%d %H:%M:%S')}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    command = sys.argv[1]

    if command == "check":
        sys.exit(check())
    elif command == "record_success":
        record_success()
    elif command == "record_failure":
        record_failure()
    elif command == "reset":
        reset()
    elif command == "status":
        status()
    else:
        print(f"❌ 未知命令: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
