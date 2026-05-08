#!/usr/bin/env python3
import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from queue_execution_bridge import slugify

POST_TASK_CLOSEOUT_VERSION = "subagent-post-task-closeout-v1"


def now_shanghai_iso() -> str:
    return datetime.now(ZoneInfo("Asia/Shanghai")).isoformat()


def load_json(path_str: str):
    return json.loads(Path(path_str).resolve().read_text(encoding="utf-8"))


def save_json(path_str: str, payload: dict):
    path = Path(path_str).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run(cmd, cwd: Path):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return {
        "ok": proc.returncode == 0,
        "returncode": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
    }


def resolve_paths(launcher_state_path: Path, launcher_state: dict, explicit_archive_dir: str | None):
    closeout = launcher_state.get("closeout") or {}
    progress = launcher_state.get("progress") or {}
    selected_title = launcher_state.get("selected_title") or ((launcher_state.get("handoff_packet") or {}).get("title")) or launcher_state_path.stem
    slug = slugify(selected_title)
    archive_dir = Path(explicit_archive_dir).resolve() if explicit_archive_dir else launcher_state_path.parent / "archive" / slug
    session_state_path = closeout.get("session_state_path") or progress.get("session_state_path")
    if not session_state_path:
        default_session = launcher_state_path.resolve().parents[1] / "SESSION-STATE.md"
        session_state_path = str(default_session) if default_session.exists() else None
    return {
        "archive_dir": archive_dir,
        "selected_title": selected_title,
        "progress_state_path": Path(progress.get("progress_state_path")).resolve() if progress.get("progress_state_path") else None,
        "closeout_state_path": Path(closeout.get("closeout_state_path")).resolve() if closeout.get("closeout_state_path") else None,
        "session_state_path": Path(session_state_path).resolve() if session_state_path else None,
    }


def write_session_state_closeout_note(path: Path, *, launcher_state_path: Path, launcher_state: dict, archive_summary_path: Path, commit_plan: dict):
    closeout = launcher_state.get("closeout") or {}
    lines = [
        "# SESSION-STATE.md",
        "",
        "## 当前任务",
        "本轮后台任务已完成并归档。",
        "",
        "## Closeout Snapshot",
        f"- Last Closed Task: `{launcher_state.get('selected_title') or launcher_state_path.stem}`",
        f"- Queue Transition: `{closeout.get('queue_transition') or 'unknown'}`",
        f"- Feishu Doc: `{closeout.get('doc_url') or 'none'}`",
        f"- Archive Summary: `{archive_summary_path}`",
        f"- Commit Mode: `{commit_plan.get('mode')}`",
        f"- Commit Note: {commit_plan.get('reason')}",
        "",
        "## Next Step",
        "如需开启下一项任务，请基于 archive summary 或 QUEUE.md 继续发车。",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_archive_summary(path: Path, *, launcher_state_path: Path, launcher_state: dict, copied_files: list[dict], git_snapshot: dict, commit_plan: dict):
    closeout = launcher_state.get("closeout") or {}
    done_authority = launcher_state.get("done_authority") or {}
    lines = [
        f"# Closeout Archive｜{launcher_state.get('selected_title') or launcher_state_path.stem}",
        "",
        f"- Archived At: `{now_shanghai_iso()}`",
        f"- Launcher State: `{launcher_state_path}`",
        f"- Queue Transition: `{closeout.get('queue_transition') or 'unknown'}`",
        f"- Doc URL: `{closeout.get('doc_url') or 'none'}`",
        f"- Authoritative State: `{done_authority.get('authoritative_state') or 'unknown'}`",
        "",
        "## Copied Artifacts",
    ]
    if copied_files:
        lines.extend(f"- `{item['source']}` -> `{item['target']}`" for item in copied_files)
    else:
        lines.append("- 无可复制归档文件")
    lines.extend(
        [
            "",
            "## Git Snapshot",
            f"- Dirty Files: `{git_snapshot.get('dirty_file_count', 0)}`",
            f"- Commit Mode: `{commit_plan.get('mode')}`",
            f"- Safe To Auto Commit: `{commit_plan.get('safe_to_auto_commit')}`",
            f"- Reason: {commit_plan.get('reason')}",
            "",
            "## Suggested Commit",
            "```bash",
            commit_plan.get("command") or "# no safe commit command generated",
            "```",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_commit_plan(workspace: Path, launcher_state_path: Path, git_snapshot: dict, *, mode: str):
    dirty_files = git_snapshot.get("dirty_files") or []
    relevant_prefixes = [
        "skills/orchestration-frontdoor/",
        "tasks/QUEUE.md",
        "tasks/subagent-",
        "SESSION-STATE.md",
        "docs/plans/",
        "memory/",
    ]
    scoped = [item for item in dirty_files if any(item.startswith(prefix) for prefix in relevant_prefixes)]
    unrelated = [item for item in dirty_files if item not in scoped]
    title = launcher_state_path.stem.replace("subagent-launcher-state-", "").replace("-", " ")
    command = None
    safe_to_auto_commit = False
    reason = "git clean snapshot not yet evaluated"

    if not scoped:
        reason = "no scoped dirty files detected for this task"
    elif unrelated:
        reason = f"workspace still has unrelated dirty files: {len(unrelated)}"
        command = "git add " + " ".join(sorted(set(scoped))) + f" && git commit -m \"chore: close out {title}\""
    else:
        safe_to_auto_commit = True
        reason = "dirty files are limited to closeout-scoped paths"
        command = "git add " + " ".join(sorted(set(scoped))) + f" && git commit -m \"chore: close out {title}\""

    if mode == "none":
        reason = "commit planning disabled"
        command = None
        safe_to_auto_commit = False
    return {
        "mode": mode,
        "safe_to_auto_commit": safe_to_auto_commit,
        "reason": reason,
        "scoped_dirty_files": scoped,
        "unrelated_dirty_files": unrelated,
        "command": command,
    }


def git_snapshot(workspace: Path):
    result = run(["git", "status", "--short"], cwd=workspace)
    dirty_files = []
    if result["ok"]:
        for raw in result["stdout"].splitlines():
            text = raw.rstrip()
            if not text:
                continue
            dirty_files.append(text[3:] if len(text) > 3 else text)
    return {
        "ok": result["ok"],
        "dirty_file_count": len(dirty_files),
        "dirty_files": dirty_files,
        "stderr": result["stderr"],
    }


def maybe_commit(workspace: Path, commit_plan: dict):
    command = commit_plan.get("command")
    if not command:
        return {"ok": True, "executed": False, "reason": commit_plan.get("reason")}
    proc = subprocess.run(command, cwd=workspace, shell=True, capture_output=True, text=True)
    return {
        "ok": proc.returncode == 0,
        "executed": True,
        "returncode": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
    }


def run_post_task_closeout(launcher_state_path: Path, *, archive_dir: str | None = None, write: bool = False, commit_mode: str = "plan"):
    launcher_state = load_json(str(launcher_state_path))
    workspace = launcher_state_path.resolve().parents[1]
    paths = resolve_paths(launcher_state_path, launcher_state, archive_dir)
    archive_root = paths["archive_dir"]
    copied_files = []

    source_paths = [
        launcher_state_path,
        paths["progress_state_path"],
        paths["closeout_state_path"],
        paths["session_state_path"],
    ]
    if write:
        archive_root.mkdir(parents=True, exist_ok=True)
        for source in source_paths:
            if source is None or not source.exists():
                continue
            target = archive_root / source.name
            if source.resolve() != target.resolve():
                shutil.copy2(source, target)
            copied_files.append({"source": str(source), "target": str(target)})

    git_state = git_snapshot(workspace)
    commit_plan = build_commit_plan(workspace, launcher_state_path, git_state, mode=commit_mode)
    commit_result = {"ok": True, "executed": False, "reason": "commit not requested"}
    if write and commit_mode == "auto" and commit_plan.get("safe_to_auto_commit"):
        commit_result = maybe_commit(workspace, commit_plan)

    archive_summary_path = archive_root / "closeout-summary.md"
    if write:
        write_archive_summary(
            archive_summary_path,
            launcher_state_path=launcher_state_path,
            launcher_state=launcher_state,
            copied_files=copied_files,
            git_snapshot=git_state,
            commit_plan=commit_plan,
        )
        if paths["session_state_path"]:
            write_session_state_closeout_note(
                paths["session_state_path"],
                launcher_state_path=launcher_state_path,
                launcher_state=launcher_state,
                archive_summary_path=archive_summary_path,
                commit_plan=commit_plan,
            )

    result = {
        "ok": True,
        "post_task_closeout_version": POST_TASK_CLOSEOUT_VERSION,
        "launcher_state_path": str(launcher_state_path),
        "selected_title": paths["selected_title"],
        "archive_dir": str(archive_root),
        "archive_summary_path": str(archive_summary_path),
        "copied_files": copied_files,
        "git_snapshot": git_state,
        "commit_plan": commit_plan,
        "commit_result": commit_result,
        "writes": {
            "archive_written": bool(write),
            "session_state_updated": bool(write and paths["session_state_path"]),
            "commit_attempted": bool(write and commit_mode == "auto" and commit_plan.get("safe_to_auto_commit")),
        },
    }
    launcher_state["post_task_closeout"] = result
    if write:
        save_json(str(launcher_state_path), launcher_state)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--launcher-state", required=True)
    parser.add_argument("--archive-dir")
    parser.add_argument("--commit-mode", choices=["none", "plan", "auto"], default="plan")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--post-task-closeout-state", help="Optional dedicated state json path")
    args = parser.parse_args()

    launcher_state_path = Path(args.launcher_state).resolve()
    result = run_post_task_closeout(
        launcher_state_path,
        archive_dir=args.archive_dir,
        write=args.write,
        commit_mode=args.commit_mode,
    )
    if args.post_task_closeout_state:
        save_json(args.post_task_closeout_state, result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
