#!/usr/bin/env python3
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUPERVISOR = ROOT / "scripts" / "subagent_orphan_supervisor.py"
FIXTURE = ROOT / "fixtures" / "queue_orphan_supervisor_base.md"


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return json.loads(proc.stdout)


def build_launcher_state(queue_path: Path, progress_state_path: Path, session_state_path: Path):
    return {
        "ok": True,
        "launcher_version": "subagent-handoff-runner-v1",
        "selected_title": "@demo-agent: 桥接夹具（orphan supervisor smoke path）",
        "queue_path": str(queue_path),
        "agent_id": "demo-agent",
        "parent_session_key": "agent:demo-agent:main",
        "parent_session_id": "main-smoke-session",
        "child_session_key": "agent:demo-agent:subagent:orphan-smoke-old",
        "child_session_id": "orphan-smoke-old-id",
        "runtime": "subagent",
        "handoff_packet": {
            "title": "@demo-agent: 桥接夹具（orphan supervisor smoke path）",
            "runtime": "subagent",
            "agent_id": "demo-agent",
            "parent_session_key_hint": "agent:demo-agent:main",
            "goal": "Detect and resume an orphaned in-progress task without rebuilding the orchestration stack.",
            "done": "supervisor chooses resume/no-op/blocked correctly and can mock-resume the orphaned task.",
            "reply": "orphan supervisor smoke ok",
            "handoff": "Reuse the existing handoff packet and continuation state.",
            "checkpoint": "active => no-op; orphaned => resume; missing progress => blocked",
            "return_to_main": "Report whether orphan detection and safe resume both worked.",
            "task_text": "目标：\n- orphan supervisor smoke\n\n约束：\n- 只做内部 smoke，不做外部发送\n\n完成定义：\n- 验证 supervisor 能正确做出 resume/no-op/blocked 决策\n\n输出要求：\n- 返回 smoke 结果\n",
        },
        "progress": {
            "progress_version": "subagent-progress-runner-v1",
            "progress_state_path": str(progress_state_path),
            "session_state_path": str(session_state_path),
            "current_milestone": "阶段一：等待 orphan supervisor",
            "current_status": "in_progress",
            "current_note": "原 child 已离场，等待 supervisor 决策",
            "history_count": 1,
            "updated_at": "2026-03-23T07:00:00+08:00",
        },
        "closeout": {
            "closeout_version": "subagent-closeout-runner-v1",
            "closeout_state_path": str(queue_path.parent / "subagent-closeout-state-orphan-supervisor-smoke.json"),
            "session_state_path": str(session_state_path),
        },
    }


def build_progress_state(launcher_state_path: Path, progress_state_path: Path, session_state_path: Path):
    return {
        "ok": True,
        "progress_version": "subagent-progress-runner-v1",
        "launcher_state_path": str(launcher_state_path),
        "progress_state_path": str(progress_state_path),
        "session_state_path": str(session_state_path),
        "progress": {
            "action": "append",
            "current_milestone": "阶段一：等待 orphan supervisor",
            "current_status": "in_progress",
            "current_note": "原 child 已离场，等待 supervisor 决策",
            "updated_at": "2026-03-23T07:00:00+08:00",
            "history_count": 1,
        },
    }


def build_registry(child_session_key: str, *, ended_at):
    return {
        "version": 2,
        "runs": {
            "orphan-smoke-run": {
                "runId": "orphan-smoke-run",
                "childSessionKey": child_session_key,
                "requesterSessionKey": "agent:demo-agent:main",
                "task": "orphan supervisor smoke task",
                "createdAt": 1774220000000,
                "startedAt": 1774220001000,
                "endedAt": ended_at,
            }
        },
    }


def prepare_case(temp_root: Path):
    tasks_dir = temp_root / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    queue_path = tasks_dir / "QUEUE.md"
    queue_path.write_text(FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")
    session_state_path = temp_root / "SESSION-STATE.md"
    launcher_state_path = tasks_dir / "subagent-launcher-state-orphan-supervisor-smoke.json"
    progress_state_path = tasks_dir / "subagent-progress-state-orphan-supervisor-smoke.json"
    registry_path = temp_root / ".openclaw" / "subagents" / "runs.json"
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    launcher_state_path.write_text(
        json.dumps(build_launcher_state(queue_path, progress_state_path, session_state_path), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    progress_state_path.write_text(
        json.dumps(build_progress_state(launcher_state_path, progress_state_path, session_state_path), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return queue_path, launcher_state_path, progress_state_path, session_state_path, registry_path


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="orphan-supervisor-smoke-"))

    # Case 1: active run => no_op
    case1_root = temp_root / "case-active"
    queue_path, launcher_state_path, progress_state_path, session_state_path, registry_path = prepare_case(case1_root)
    launcher = json.loads(launcher_state_path.read_text(encoding="utf-8"))
    registry_path.write_text(
        json.dumps(build_registry(launcher["child_session_key"], ended_at=None), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    active = run_json(
        [
            "python3",
            str(SUPERVISOR),
            "--launcher-state",
            str(launcher_state_path),
            "--registry",
            str(registry_path),
            "--progress-state",
            str(progress_state_path),
            "--session-state",
            str(session_state_path),
            "--write",
        ],
        cwd=case1_root,
    )
    if active.get("decision") != "no_op":
        raise RuntimeError(f"expected no_op for active case: {json.dumps(active, ensure_ascii=False, indent=2)}")
    if active.get("active_subagents") != 1:
        raise RuntimeError(f"expected active_subagents=1: {json.dumps(active, ensure_ascii=False, indent=2)}")

    # Case 2: orphaned run => resume(mock)
    case2_root = temp_root / "case-orphaned"
    queue_path, launcher_state_path, progress_state_path, session_state_path, registry_path = prepare_case(case2_root)
    launcher = json.loads(launcher_state_path.read_text(encoding="utf-8"))
    registry_path.write_text(
        json.dumps(build_registry(launcher["child_session_key"], ended_at=1774220100000), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    resumed = run_json(
        [
            "python3",
            str(SUPERVISOR),
            "--launcher-state",
            str(launcher_state_path),
            "--registry",
            str(registry_path),
            "--progress-state",
            str(progress_state_path),
            "--session-state",
            str(session_state_path),
            "--resume-mode",
            "mock",
            "--write",
        ],
        cwd=case2_root,
    )
    if resumed.get("decision") != "resume":
        raise RuntimeError(f"expected resume for orphaned case: {json.dumps(resumed, ensure_ascii=False, indent=2)}")
    if resumed.get("active_subagents") != 0:
        raise RuntimeError(f"expected active_subagents=0 before resume: {json.dumps(resumed, ensure_ascii=False, indent=2)}")
    if resumed.get("resumed", {}).get("mode") != "mock":
        raise RuntimeError(f"expected mock resume metadata: {json.dumps(resumed, ensure_ascii=False, indent=2)}")
    if not resumed.get("writes", {}).get("supervisor_state_written"):
        raise RuntimeError("supervisor-state should be written in resume case")
    updated_launcher = json.loads(launcher_state_path.read_text(encoding="utf-8"))
    if updated_launcher.get("supervisor", {}).get("decision") != "resume":
        raise RuntimeError("launcher-state did not retain supervisor resume decision")
    if not str(updated_launcher.get("child_session_key", "")).startswith("agent:demo-agent:subagent:mock-"):
        raise RuntimeError("launcher-state child_session_key was not replaced by mock resume child")
    if "已触发 resume handoff" not in session_state_path.read_text(encoding="utf-8"):
        raise RuntimeError("SESSION-STATE should mention that resume handoff was triggered")

    # Case 3: missing progress => blocked
    case3_root = temp_root / "case-blocked"
    queue_path, launcher_state_path, progress_state_path, session_state_path, registry_path = prepare_case(case3_root)
    launcher = json.loads(launcher_state_path.read_text(encoding="utf-8"))
    launcher.pop("progress", None)
    launcher_state_path.write_text(json.dumps(launcher, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    progress_state_path.unlink()
    registry_path.write_text(
        json.dumps(build_registry(launcher["child_session_key"], ended_at=1774220100000), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    blocked = run_json(
        [
            "python3",
            str(SUPERVISOR),
            "--launcher-state",
            str(launcher_state_path),
            "--registry",
            str(registry_path),
            "--session-state",
            str(session_state_path),
            "--write",
        ],
        cwd=case3_root,
    )
    if blocked.get("decision") != "blocked":
        raise RuntimeError(f"expected blocked for missing-progress case: {json.dumps(blocked, ensure_ascii=False, indent=2)}")
    if "unable to reliably resolve" not in blocked.get("reason", ""):
        raise RuntimeError(f"blocked reason should explain state-resolution failure: {json.dumps(blocked, ensure_ascii=False, indent=2)}")

    # Real-ish regression: copy current phase27 state, confirm current live run resolves to no_op.
    realish_root = temp_root / "case-realish"
    realish_root.mkdir(parents=True, exist_ok=True)
    real_queue = realish_root / "tasks"
    real_queue.mkdir(parents=True, exist_ok=True)
    shutil.copy2(Path.cwd() / "tasks" / "QUEUE.md", real_queue / "QUEUE.md")
    shutil.copy2(Path.cwd() / "tasks" / "subagent-launcher-state-phase27-orphan-supervisor.json", real_queue / "subagent-launcher-state-phase27-orphan-supervisor.json")
    shutil.copy2(Path.cwd() / "tasks" / "subagent-progress-state-phase27-orphan-supervisor.json", real_queue / "subagent-progress-state-phase27-orphan-supervisor.json")
    realish = run_json(
        [
            "python3",
            str(SUPERVISOR),
            "--launcher-state",
            str(real_queue / "subagent-launcher-state-phase27-orphan-supervisor.json"),
            "--progress-state",
            str(real_queue / "subagent-progress-state-phase27-orphan-supervisor.json"),
            "--registry",
            str(Path.home() / ".openclaw" / "subagents" / "runs.json"),
        ],
        cwd=Path.cwd(),
    )
    if realish.get("decision") != "no_op":
        raise RuntimeError(f"expected current real-ish phase27 state to be no_op while subagent is active: {json.dumps(realish, ensure_ascii=False, indent=2)}")

    print(
        json.dumps(
            {
                "ok": True,
                "supervisor_version": resumed.get("supervisor_version"),
                "cases": {
                    "active": {"decision": active.get("decision"), "active_subagents": active.get("active_subagents")},
                    "orphaned": {"decision": resumed.get("decision"), "resume_mode": resumed.get("resumed", {}).get("mode")},
                    "blocked": {"decision": blocked.get("decision")},
                    "realish": {"decision": realish.get("decision"), "active_subagents": realish.get("active_subagents")},
                },
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
