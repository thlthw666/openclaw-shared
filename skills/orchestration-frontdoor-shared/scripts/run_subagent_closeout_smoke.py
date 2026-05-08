#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "subagent_closeout_runner.py"
FIXTURE = ROOT / "fixtures" / "queue_closeout_base.md"


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return json.loads(proc.stdout)


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="subagent-closeout-smoke-"))
    tasks_dir = temp_root / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    queue_path = tasks_dir / "QUEUE.md"
    queue_path.write_text(FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")

    launcher_state_path = tasks_dir / "subagent-launcher-state-closeout-smoke.json"
    closeout_state_path = tasks_dir / "subagent-closeout-state-closeout-smoke.json"
    child_session_id = "child-session-smoke"
    child_session_key = "agent:demo-agent:subagent:closeout-smoke"

    session_dir = temp_root / ".openclaw" / "agents" / "demo-agent" / "sessions"
    session_dir.mkdir(parents=True, exist_ok=True)
    session_log_path = session_dir / f"{child_session_id}.jsonl"
    session_log_path.write_text(
        "\n".join(
            [
                json.dumps(
                    {
                        "type": "message",
                        "id": "m1",
                        "timestamp": "2026-03-22T13:40:00.000Z",
                        "message": {
                            "role": "assistant",
                            "content": [{"type": "text", "text": "closeout smoke ok\n飞书文档：<https://www.feishu.cn/docx/closeout-smoke>"}],
                        },
                    },
                    ensure_ascii=False,
                )
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    launcher_state_path.write_text(
        json.dumps(
            {
                "ok": True,
                "launcher_version": "subagent-handoff-runner-v1",
                "selected_title": "@demo-agent: 桥接夹具（closeout smoke path）",
                "queue_path": str(queue_path),
                "agent_id": "demo-agent",
                "owner": {
                    "label": "@research-agent",
                    "agent_id": "research-agent",
                    "session_key": "agent:research-agent:main",
                    "session_id": "owner-parent-session-smoke",
                    "source": "queue_meta"
                },
                "parent_session_key": "agent:research-agent:main",
                "parent_session_id": "owner-parent-session-smoke",
                "child_session_key": child_session_key,
                "child_session_id": child_session_id,
                "runtime": "subagent",
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    result = run_json(
        [
            "python3",
            str(RUNNER),
            "--launcher-state",
            str(launcher_state_path),
            "--session-log",
            str(session_log_path),
            "--closeout-state",
            str(closeout_state_path),
            "--announce-mode",
            "mock",
            "--write",
        ],
        cwd=temp_root,
    )

    if result.get("queue", {}).get("queue_transition") != "In Progress -> Done":
        raise RuntimeError(f"unexpected queue transition: {json.dumps(result, ensure_ascii=False, indent=2)}")
    if not result.get("writes", {}).get("launcher_state_updated"):
        raise RuntimeError("launcher-state was not updated")
    if not result.get("writes", {}).get("closeout_state_written"):
        raise RuntimeError("closeout-state was not written")
    if not result.get("broadcast", {}).get("sent"):
        raise RuntimeError(f"expected visible closeout broadcast: {json.dumps(result, ensure_ascii=False, indent=2)}")
    message = (result.get("broadcast") or {}).get("message") or ""
    if "飞书摘要：" in message:
        raise RuntimeError(f"closeout template still leaks dangling label: {json.dumps(result, ensure_ascii=False, indent=2)}")
    if "交付链接：当前任务默认应优先回飞书 doc_url" in message:
        raise RuntimeError(f"closeout template still leaks fallback placeholder despite doc_url: {json.dumps(result, ensure_ascii=False, indent=2)}")
    if "<>" in message:
        raise RuntimeError(f"closeout template still leaks empty angle-bracket placeholder: {json.dumps(result, ensure_ascii=False, indent=2)}")
    if "前台 Owner：@research-agent" not in message:
        raise RuntimeError(f"closeout message lost explicit owner identity: {json.dumps(result, ensure_ascii=False, indent=2)}")

    updated_queue = queue_path.read_text(encoding="utf-8")
    done_chunk = updated_queue.split("## Done", 1)[1]
    in_progress_chunk = updated_queue.split("## In Progress", 1)[1].split("## Blocked", 1)[0]
    if "桥接夹具（closeout smoke path）" not in done_chunk:
        raise RuntimeError("closeout smoke task was not written into Done")
    if "桥接夹具（closeout smoke path）" in in_progress_chunk:
        raise RuntimeError("closeout smoke task still exists in In Progress")

    updated_launcher = json.loads(launcher_state_path.read_text(encoding="utf-8"))
    if ((updated_launcher.get("closeout") or {}).get("owner_agent_id")) != "research-agent":
        raise RuntimeError(f"launcher-state closeout payload did not persist owner_agent_id: {json.dumps(updated_launcher, ensure_ascii=False, indent=2)}")
    closeout_visibility = ((updated_launcher.get("visible_broadcast") or {}).get("closeout") or {})
    if closeout_visibility.get("last_announced_signature") is None:
        raise RuntimeError("launcher-state did not persist closeout visible cursor")

    print(
        json.dumps(
            {
                "ok": True,
                "closeout_version": result.get("closeout_version"),
                "queue_transition": result.get("queue", {}).get("queue_transition"),
                "doc_url": result.get("child_result", {}).get("doc_url"),
                "owner_agent_id": (updated_launcher.get("closeout") or {}).get("owner_agent_id"),
                "broadcast_signature": result.get("broadcast", {}).get("signature"),
                "launcher_state_path": str(launcher_state_path),
                "closeout_state_path": str(closeout_state_path),
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
