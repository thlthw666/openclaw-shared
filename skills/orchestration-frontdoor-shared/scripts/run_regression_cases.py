#!/usr/bin/env python3
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures"
FRONTDOOR = ROOT / "scripts" / "frontdoor_write.py"


def seed_workspace() -> Path:
    temp_root = Path(tempfile.mkdtemp(prefix="frontdoor-regression-"))
    tasks_dir = temp_root / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    (tasks_dir / "QUEUE.md").write_text((FIXTURES / "queue_base.md").read_text(encoding="utf-8"), encoding="utf-8")
    (tasks_dir / "RUNTIME_TASKS.md").write_text((FIXTURES / "runtime_tasks_base.md").read_text(encoding="utf-8"), encoding="utf-8")
    return temp_root


def run_case(name: str, payload: dict, *, profile=None, expected_action=None, expected_exit=0, on_duplicate=None, expected_section=None, expect_preview=False, expected_target_suffix=None, assert_replaced_text=None, assert_contains_texts=None):
    workspace = seed_workspace()
    payload_path = workspace / f"{name}.json"
    payload_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    cmd = [sys.executable, str(FRONTDOOR), "--input", str(payload_path), "--write"]
    if profile:
        cmd += ["--profile", profile]
    if on_duplicate:
        cmd += ["--on-duplicate", on_duplicate]

    proc = subprocess.run(cmd, cwd=workspace, capture_output=True, text=True)
    if proc.returncode != expected_exit:
        raise AssertionError(f"{name}: expected exit {expected_exit}, got {proc.returncode}: {proc.stdout}\n{proc.stderr}")

    try:
        result = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise AssertionError(f"{name}: invalid JSON output: {proc.stdout}") from exc

    if expected_action is not None and result.get("action") != expected_action:
        raise AssertionError(f"{name}: expected action {expected_action}, got {result.get('action')}")
    if expected_section is not None and result.get("section") != expected_section:
        raise AssertionError(f"{name}: expected section {expected_section}, got {result.get('section')}")
    if expected_target_suffix is not None and not str(result.get("target_file", "")).endswith(expected_target_suffix):
        raise AssertionError(f"{name}: expected target suffix {expected_target_suffix}, got {result.get('target_file')}")
    if expect_preview and not result.get("duplicate_hit", {}).get("preview"):
        raise AssertionError(f"{name}: expected duplicate preview, got {result}")
    if assert_replaced_text or assert_contains_texts:
        target = Path(result["target_file"])
        content = target.read_text(encoding="utf-8")
        if assert_replaced_text and assert_replaced_text not in content:
            raise AssertionError(f"{name}: expected replaced text not found in {target}")
        for needle in assert_contains_texts or []:
            if needle not in content:
                raise AssertionError(f"{name}: expected text not found in {target}: {needle}")
    return {"name": name, "profile": profile or "default", "result": result}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", help="Optional profile name/path passed through to frontdoor_write.py")
    args = parser.parse_args()

    queue_same = {
        "task_name": "@demo-agent: 方案 B 第十七阶段（回归夹具 / golden cases）",
        "task_class": "report",
        "runtime": "current-session",
        "goal": "把 frontdoor 当前关键语义固化成可执行回归样本，降低后续重构回归风险",
        "done": "至少覆盖 noop / error / skip / replace / preview 这 5 类关键行为",
        "blocked": "若夹具成本过高，则先保留最小高价值样本集",
        "reply": "开始时占位；完成后给夹具范围与回归结果",
        "status": "in_progress",
    }
    queue_diff = {
        **queue_same,
        "done": "同标题不同正文时应继续走 duplicate guard，而不是被误判为 noop",
        "reply": "diff regression running",
    }
    ready_insert = {
        "task_name": "@demo-agent: 回归新增 Ready 样本",
        "task_class": "report",
        "runtime": "current-session",
        "goal": "验证新任务写入 Ready section",
        "done": "条目被插入 Ready",
        "blocked": "写入失败",
        "reply": "仅作回归",
        "status": "ready",
    }
    owner_ready = {
        "task_name": "@demo-agent: owner contract queue schema smoke",
        "task_class": "report",
        "runtime": "subagent",
        "goal": "验证 queue 写入可保留 invoking owner contract",
        "done": "Owner / Owner-Agent / Owner-Session-Key 会被写入 queue block",
        "blocked": "owner 字段缺失或顺序漂移",
        "reply": "回归检查 owner schema",
        "status": "ready",
        "owner": "@research-agent",
        "owner_agent": "research-agent",
        "owner_session_key": "agent:research-agent:main",
    }
    legacy_cron = {
        "task_name": "一键入口临时验证项",
        "task_class": "inspection",
        "runtime": "cron",
        "goal": "验证 cron inactive 条目被映射到 legacy section",
        "done": "条目被正确插入 legacy section",
        "blocked": "section 推断错误",
        "reply": "仅作回归",
        "schedule": "每周二 10:00 (Asia/Shanghai)",
        "trigger": "运行 regression case",
        "delivery": "不对外发送",
        "quiet_hours": "23:00-08:00 非紧急不打扰",
        "status": "inactive",
    }

    cases = [
        run_case("queue_insert_ready", ready_insert, profile=args.profile, expected_action="insert", expected_section="Ready", expected_target_suffix="tasks/QUEUE.md"),
        run_case("queue_insert_owner_schema", owner_ready, profile=args.profile, expected_action="insert", expected_section="Ready", expected_target_suffix="tasks/QUEUE.md", assert_contains_texts=["Owner: @research-agent", "Owner-Agent: research-agent", "Owner-Session-Key: agent:research-agent:main"]),
        run_case("queue_duplicate_noop", queue_same, profile=args.profile, expected_action="noop", expected_section="In Progress", expected_target_suffix="tasks/QUEUE.md", expect_preview=True),
        run_case("queue_duplicate_error", queue_diff, profile=args.profile, expected_exit=1, expected_section="In Progress", expected_target_suffix="tasks/QUEUE.md", expect_preview=True),
        run_case("queue_duplicate_skip", queue_diff, profile=args.profile, expected_action="skip", expected_section="In Progress", expected_target_suffix="tasks/QUEUE.md", on_duplicate="skip", expect_preview=True),
        run_case("queue_duplicate_replace", queue_diff, profile=args.profile, expected_action="replace", expected_section="In Progress", expected_target_suffix="tasks/QUEUE.md", on_duplicate="replace", expect_preview=True, assert_replaced_text="diff regression running"),
        run_case("runtime_insert_legacy", legacy_cron, profile=args.profile, expected_action="insert", expected_section="Inactive / Legacy Cron Rules", expected_target_suffix="tasks/RUNTIME_TASKS.md"),
    ]

    print(json.dumps({"ok": True, "profile": args.profile or "default", "case_count": len(cases), "cases": cases}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
