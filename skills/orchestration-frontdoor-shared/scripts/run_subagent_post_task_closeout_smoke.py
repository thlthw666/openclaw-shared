#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "subagent_post_task_closeout.py"


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return json.loads(proc.stdout)


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="subagent-post-task-closeout-smoke-"))
    subprocess.run(["git", "init"], cwd=temp_root, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "smoke@example.com"], cwd=temp_root, check=True)
    subprocess.run(["git", "config", "user.name", "Smoke Test"], cwd=temp_root, check=True)

    tasks_dir = temp_root / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    launcher_state_path = tasks_dir / "subagent-launcher-state-post-task-smoke.json"
    progress_state_path = tasks_dir / "subagent-progress-state-post-task-smoke.json"
    closeout_state_path = tasks_dir / "subagent-closeout-state-post-task-smoke.json"
    session_state_path = temp_root / "SESSION-STATE.md"
    launcher_state_path.write_text(
        json.dumps(
            {
                "selected_title": "@demo-agent: post task smoke",
                "progress": {"progress_state_path": str(progress_state_path)},
                "closeout": {
                    "closed_out": True,
                    "queue_transition": "In Progress -> Done",
                    "doc_url": "https://www.feishu.cn/docx/post-task-smoke",
                    "closeout_state_path": str(closeout_state_path),
                    "session_state_path": str(session_state_path),
                },
                "done_authority": {"authoritative_state": "completed"},
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    progress_state_path.write_text('{"ok": true}\n', encoding="utf-8")
    closeout_state_path.write_text('{"ok": true}\n', encoding="utf-8")
    session_state_path.write_text('# SESSION-STATE\n', encoding="utf-8")

    result = run_json(
        [
            "python3",
            str(RUNNER),
            "--launcher-state",
            str(launcher_state_path),
            "--write",
            "--commit-mode",
            "plan",
        ],
        cwd=temp_root,
    )

    archive_dir = Path(result.get("archive_dir"))
    archive_summary = Path(result.get("archive_summary_path"))
    if not archive_dir.exists() or not archive_summary.exists():
        raise RuntimeError(f"expected archive artifacts: {json.dumps(result, ensure_ascii=False, indent=2)}")
    if len(result.get("copied_files") or []) < 3:
        raise RuntimeError(f"expected copied files into archive: {json.dumps(result, ensure_ascii=False, indent=2)}")
    if result.get("commit_plan", {}).get("mode") != "plan":
        raise RuntimeError(f"expected commit planning mode: {json.dumps(result, ensure_ascii=False, indent=2)}")

    print(
        json.dumps(
            {
                "ok": True,
                "archive_dir": str(archive_dir),
                "archive_summary_path": str(archive_summary),
                "copied_file_count": len(result.get("copied_files") or []),
                "commit_reason": result.get("commit_plan", {}).get("reason"),
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
