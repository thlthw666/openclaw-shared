#!/usr/bin/env python3
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "subagent_delivery_plan.py"


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return json.loads(proc.stdout)


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="subagent-delivery-plan-smoke-"))
    tasks_dir = temp_root / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    launcher_state_path = tasks_dir / "subagent-launcher-state-delivery-smoke.json"
    body_path = temp_root / "report.md"
    delivery_state_path = tasks_dir / "subagent-delivery-state-delivery-smoke.json"

    launcher_state_path.write_text(
        json.dumps(
            {
                "selected_title": "@demo-agent: 周度市场复盘报告",
                "handoff_packet": {
                    "title": "@demo-agent: 周度市场复盘报告",
                    "goal": "产出一份结构化复盘报告并优先回飞书链接",
                },
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    body_path.write_text("## 市场概览\n\n- 指数回暖\n\n## 结论\n\n- 继续观察成交量", encoding="utf-8")

    result = run_json(
        [
            "python3",
            str(RUNNER),
            "--launcher-state",
            str(launcher_state_path),
            "--body-file",
            str(body_path),
            "--summary",
            "本周市场修复，报告默认先写飞书。",
            "--write-json",
            str(delivery_state_path),
        ],
        cwd=temp_root,
    )

    if result.get("delivery_kind") != "feishu_doc_first":
        raise RuntimeError(f"expected feishu_doc_first: {json.dumps(result, ensure_ascii=False, indent=2)}")
    if (result.get("reply_contract") or {}).get("prefer") != "doc_url_first":
        raise RuntimeError(f"expected doc_url_first reply contract: {json.dumps(result, ensure_ascii=False, indent=2)}")
    if (result.get("feishu_plan") or {}).get("step_count", 0) < 1:
        raise RuntimeError(f"expected feishu plan steps: {json.dumps(result, ensure_ascii=False, indent=2)}")
    if not delivery_state_path.exists():
        raise RuntimeError("delivery state json was not written")

    print(
        json.dumps(
            {
                "ok": True,
                "delivery_kind": result.get("delivery_kind"),
                "doc_title": result.get("doc_title"),
                "chunk_count": result.get("chunk_count"),
                "runner_command_template": result.get("runner_command_template"),
                "delivery_state_path": str(delivery_state_path),
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
