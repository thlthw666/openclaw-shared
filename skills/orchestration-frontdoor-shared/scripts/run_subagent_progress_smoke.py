#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROGRESS_RUNNER = ROOT / "scripts" / "subagent_progress_runner.py"
CLOSEOUT_RUNNER = ROOT / "scripts" / "subagent_closeout_runner.py"
FIXTURE = ROOT / "fixtures" / "queue_progress_base.md"


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return json.loads(proc.stdout)


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="subagent-progress-smoke-"))
    tasks_dir = temp_root / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    queue_path = tasks_dir / "QUEUE.md"
    queue_path.write_text(FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")

    launcher_state_path = tasks_dir / "subagent-launcher-state-progress-smoke.json"
    progress_state_path = tasks_dir / "subagent-progress-state-progress-smoke.json"
    closeout_state_path = tasks_dir / "subagent-closeout-state-progress-smoke.json"
    session_state_path = temp_root / "SESSION-STATE.md"
    child_session_id = "child-session-progress-smoke"
    child_session_key = "agent:demo-agent:subagent:progress-smoke"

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
                        "timestamp": "2026-03-22T14:10:00.000Z",
                        "message": {
                            "role": "assistant",
                            "content": [{"type": "text", "text": "progress smoke ok\n飞书文档：<https://www.feishu.cn/docx/progress-smoke>"}],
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
                "selected_title": "@demo-agent: 桥接夹具（progress smoke path）",
                "queue_path": str(queue_path),
                "agent_id": "demo-agent",
                "parent_session_key": "agent:demo-agent:main",
                "child_session_key": child_session_key,
                "child_session_id": child_session_id,
                "runtime": "subagent",
                "handoff_packet": {
                    "title": "@demo-agent: 桥接夹具（progress smoke path）",
                    "goal": "Emit explicit milestone progress before final closeout.",
                    "done": "at least two milestone updates are written into launcher/progress state, SESSION-STATE reflects the latest milestone, and closeout still works afterwards.",
                    "reply": "progress smoke ok",
                    "checkpoint": "milestone one -> milestone two -> queue Done",
                    "return_to_main": "progress smoke ok"
                },
                "progress": {
                    "progress_version": "subagent-progress-runner-v1",
                    "progress_state_path": str(progress_state_path),
                    "session_state_path": str(session_state_path),
                    "runner_command_template": "python3 skills/orchestration-frontdoor/scripts/subagent_progress_runner.py --launcher-state '<launcher-state>' --milestone '<milestone>' --status in_progress --note '<note>' --write"
                },
                "closeout": {
                    "closeout_version": "subagent-closeout-runner-v1",
                    "closeout_state_path": str(closeout_state_path),
                    "session_state_path": str(session_state_path)
                }
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    first = run_json(
        [
            "python3",
            str(PROGRESS_RUNNER),
            "--launcher-state",
            str(launcher_state_path),
            "--milestone",
            "阶段一：开始写入 progress state",
            "--note",
            "progress smoke first milestone",
            "--announce-mode",
            "mock",
            "--write",
        ],
        cwd=temp_root,
    )
    if first.get("progress", {}).get("history_count") != 1:
        raise RuntimeError(f"unexpected first milestone result: {json.dumps(first, ensure_ascii=False, indent=2)}")
    if not first.get("broadcast", {}).get("sent"):
        raise RuntimeError(f"expected first milestone to produce a visible-broadcast mock result: {json.dumps(first, ensure_ascii=False, indent=2)}")

    second = run_json(
        [
            "python3",
            str(PROGRESS_RUNNER),
            "--launcher-state",
            str(launcher_state_path),
            "--milestone",
            "阶段二：完成真实验证",
            "--note",
            "progress smoke second milestone",
            "--announce-mode",
            "mock",
            "--write",
        ],
        cwd=temp_root,
    )

    if second.get("progress", {}).get("history_count") != 2:
        raise RuntimeError(f"expected 2 progress events: {json.dumps(second, ensure_ascii=False, indent=2)}")
    if second.get("progress", {}).get("current_milestone") != "阶段二：完成真实验证":
        raise RuntimeError(f"latest milestone mismatch: {json.dumps(second, ensure_ascii=False, indent=2)}")
    if not second.get("writes", {}).get("progress_state_written"):
        raise RuntimeError("progress-state was not written")
    if not second.get("writes", {}).get("session_state_updated"):
        raise RuntimeError("SESSION-STATE was not updated")
    if not second.get("broadcast", {}).get("sent"):
        raise RuntimeError(f"expected second milestone to produce a visible-broadcast mock result: {json.dumps(second, ensure_ascii=False, indent=2)}")

    third = run_json(
        [
            "python3",
            str(PROGRESS_RUNNER),
            "--launcher-state",
            str(launcher_state_path),
            "--milestone",
            "阶段二：完成真实验证",
            "--note",
            "progress smoke second milestone",
            "--announce-mode",
            "mock",
            "--write",
        ],
        cwd=temp_root,
    )
    if third.get("progress", {}).get("action") != "noop":
        raise RuntimeError(f"expected noop on repeated milestone: {json.dumps(third, ensure_ascii=False, indent=2)}")
    if third.get("progress", {}).get("history_count") != 2:
        raise RuntimeError("repeated milestone should not grow history")
    if third.get("broadcast", {}).get("sent"):
        raise RuntimeError("repeated milestone should not rebroadcast")

    updated_session_state = session_state_path.read_text(encoding="utf-8")
    if "阶段二：完成真实验证" not in updated_session_state:
        raise RuntimeError("latest milestone missing from SESSION-STATE")

    closeout = run_json(
        [
            "python3",
            str(CLOSEOUT_RUNNER),
            "--launcher-state",
            str(launcher_state_path),
            "--session-log",
            str(session_log_path),
            "--closeout-state",
            str(closeout_state_path),
            "--write",
        ],
        cwd=temp_root,
    )

    if closeout.get("queue", {}).get("queue_transition") != "In Progress -> Done":
        raise RuntimeError(f"closeout regression after progress update: {json.dumps(closeout, ensure_ascii=False, indent=2)}")

    launcher_state = json.loads(launcher_state_path.read_text(encoding="utf-8"))
    if launcher_state.get("progress", {}).get("history_count") != 2:
        raise RuntimeError("launcher-state did not retain progress history")
    if launcher_state.get("progress", {}).get("current_milestone") != "阶段二：完成真实验证":
        raise RuntimeError("launcher-state current milestone drifted after closeout")
    closeout_message = (((launcher_state.get("visible_broadcast") or {}).get("closeout") or {}).get("last_message") or "")
    if "<>" in closeout_message or "飞书摘要：" in closeout_message:
        raise RuntimeError(f"closeout message still contains placeholder after progress flow: {json.dumps(launcher_state, ensure_ascii=False, indent=2)}")

    print(
        json.dumps(
            {
                "ok": True,
                "progress_version": second.get("progress_version"),
                "history_count": second.get("progress", {}).get("history_count"),
                "current_milestone": second.get("progress", {}).get("current_milestone"),
                "queue_transition": closeout.get("queue", {}).get("queue_transition"),
                "progress_state_path": str(progress_state_path),
                "closeout_state_path": str(closeout_state_path),
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
