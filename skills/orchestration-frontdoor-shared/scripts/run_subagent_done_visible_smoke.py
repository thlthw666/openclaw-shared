#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLOSEOUT_RUNNER = ROOT / "scripts" / "subagent_closeout_runner.py"
HEARTBEAT_BRIDGE = ROOT / "scripts" / "subagent_heartbeat_bridge.py"
FIXTURE = ROOT / "fixtures" / "queue_closeout_base.md"
FIXTURE_TITLE = "@demo-agent: 桥接夹具（closeout smoke path）"


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return json.loads(proc.stdout)


def write_session_log(path: Path, *, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "type": "message",
                "id": "m1",
                "timestamp": "2026-03-23T00:00:00.000Z",
                "message": {"role": "assistant", "content": [{"type": "text", "text": text}]},
            },
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )


def write_queue(path: Path):
    path.write_text(FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")


def write_launcher_state(path: Path, *, queue_path: Path, child_session_id: str):
    path.write_text(
        json.dumps(
            {
                "ok": True,
                "launcher_version": "subagent-handoff-runner-v1",
                "selected_title": FIXTURE_TITLE,
                "queue_path": str(queue_path),
                "agent_id": "demo-agent",
                "parent_session_key": "agent:demo-agent:main",
                "parent_session_id": "parent-session-smoke",
                "child_session_key": f"agent:demo-agent:subagent:{child_session_id}",
                "child_session_id": child_session_id,
                "runtime": "subagent",
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="subagent-done-visible-smoke-"))
    tasks_dir = temp_root / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    session_dir = temp_root / ".openclaw" / "agents" / "demo-agent" / "sessions"
    session_dir.mkdir(parents=True, exist_ok=True)

    queue_direct = tasks_dir / "QUEUE-direct.md"
    write_queue(queue_direct)
    launcher_direct = tasks_dir / "subagent-launcher-state-done-visible-direct.json"
    closeout_direct = tasks_dir / "subagent-closeout-state-done-visible-direct.json"
    write_launcher_state(
        launcher_direct,
        queue_path=queue_direct,
        child_session_id="done-visible-direct",
    )
    session_log_direct = session_dir / "done-visible-direct.jsonl"
    write_session_log(session_log_direct, text="direct closeout done\n飞书文档：<https://www.feishu.cn/docx/direct-done-visible>")

    direct = run_json(
        [
            "python3",
            str(CLOSEOUT_RUNNER),
            "--launcher-state",
            str(launcher_direct),
            "--session-log",
            str(session_log_direct),
            "--closeout-state",
            str(closeout_direct),
            "--announce-mode",
            "mock",
            "--write",
        ],
        cwd=temp_root,
    )
    if direct.get("queue", {}).get("queue_transition") != "In Progress -> Done":
        raise RuntimeError(f"direct closeout should move queue into Done: {json.dumps(direct, ensure_ascii=False, indent=2)}")
    if not direct.get("broadcast", {}).get("sent"):
        raise RuntimeError(f"direct closeout should emit final done broadcast: {json.dumps(direct, ensure_ascii=False, indent=2)}")

    direct_second = run_json(
        [
            "python3",
            str(CLOSEOUT_RUNNER),
            "--launcher-state",
            str(launcher_direct),
            "--session-log",
            str(session_log_direct),
            "--closeout-state",
            str(closeout_direct),
            "--announce-mode",
            "mock",
            "--write",
        ],
        cwd=temp_root,
    )
    if direct_second.get("broadcast", {}).get("sent"):
        raise RuntimeError(f"duplicate closeout should not rebroadcast: {json.dumps(direct_second, ensure_ascii=False, indent=2)}")

    queue_replay = tasks_dir / "QUEUE-replay.md"
    write_queue(queue_replay)
    launcher_replay = tasks_dir / "subagent-launcher-state-done-visible-replay.json"
    closeout_replay = tasks_dir / "subagent-closeout-state-done-visible-replay.json"
    write_launcher_state(
        launcher_replay,
        queue_path=queue_replay,
        child_session_id="done-visible-replay",
    )
    session_log_replay = session_dir / "done-visible-replay.jsonl"
    write_session_log(session_log_replay, text="replay closeout done\n飞书文档：<https://www.feishu.cn/docx/replay-done-visible>")

    replay_closeout = run_json(
        [
            "python3",
            str(CLOSEOUT_RUNNER),
            "--launcher-state",
            str(launcher_replay),
            "--session-log",
            str(session_log_replay),
            "--closeout-state",
            str(closeout_replay),
            "--announce-mode",
            "none",
            "--write",
        ],
        cwd=temp_root,
    )
    if replay_closeout.get("broadcast", {}).get("sent"):
        raise RuntimeError("announce-mode none should not send direct closeout broadcast")

    replay = run_json(
        [
            "python3",
            str(HEARTBEAT_BRIDGE),
            "--launcher-state",
            str(launcher_replay),
            "--announce-mode",
            "mock",
            "--write",
        ],
        cwd=temp_root,
    )
    if replay.get("counts", {}).get("closeout_sent") != 1:
        raise RuntimeError(f"heartbeat bridge should replay one pending closeout broadcast: {json.dumps(replay, ensure_ascii=False, indent=2)}")

    replay_second = run_json(
        [
            "python3",
            str(HEARTBEAT_BRIDGE),
            "--launcher-state",
            str(launcher_replay),
            "--announce-mode",
            "mock",
            "--write",
        ],
        cwd=temp_root,
    )
    if replay_second.get("counts", {}).get("closeout_sent") != 0:
        raise RuntimeError(f"heartbeat replay should dedupe final done broadcast: {json.dumps(replay_second, ensure_ascii=False, indent=2)}")

    print(
        json.dumps(
            {
                "ok": True,
                "direct": {
                    "queue_transition": direct.get("queue", {}).get("queue_transition"),
                    "broadcast_signature": direct.get("broadcast", {}).get("signature"),
                },
                "replay": {
                    "first_closeout_sent": replay.get("counts", {}).get("closeout_sent"),
                    "second_closeout_sent": replay_second.get("counts", {}).get("closeout_sent"),
                },
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
