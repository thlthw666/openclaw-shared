#!/usr/bin/env python3
import argparse
import json
import subprocess
import sys
from pathlib import Path

from subagent_runtime_consistency import reconcile_runtime_registry
from subagent_surface_consistency import build_surface_consistency
from subagent_visible_bridge import announce_closeout, announce_progress

HEARTBEAT_BRIDGE_VERSION = "subagent-heartbeat-bridge-v1"
ROOT = Path(__file__).resolve().parents[1]
SUPERVISOR = ROOT / "scripts" / "subagent_orphan_supervisor.py"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run_json(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    text = proc.stdout.strip()
    return json.loads(text) if text else {}


def is_subagent_launcher(payload: dict):
    runtime = (payload.get("runtime") or ((payload.get("handoff_packet") or {}).get("runtime")) or "").strip().lower()
    return runtime == "subagent"


def discover_launcher_states(tasks_dir: Path):
    return sorted(path for path in tasks_dir.glob("subagent-launcher-state*.json") if path.is_file())


def maybe_announce_progress(path: Path, launcher_state: dict, *, announce_mode: str, deliver: bool, timeout_ms: int, allow_repeat: bool = False, repeat_mode: str = "heartbeat_stale"):
    progress_payload = launcher_state.get("progress") or {}
    if not progress_payload:
        return {"ok": True, "sent": False, "reason": "launcher-state missing progress payload"}
    result = announce_progress(
        launcher_state,
        progress_payload,
        mode=announce_mode,
        deliver=deliver,
        timeout_ms=timeout_ms,
        allow_repeat=allow_repeat,
        repeat_mode=repeat_mode,
    )
    if result.get("sent") or launcher_state.get("visible_broadcast"):
        save_json(path, launcher_state)
    return result


def maybe_announce_closeout(path: Path, launcher_state: dict, *, announce_mode: str, deliver: bool, timeout_ms: int):
    closeout_payload = launcher_state.get("closeout") or {}
    if not closeout_payload:
        return {"ok": True, "sent": False, "reason": "launcher-state missing closeout payload"}
    result = announce_closeout(
        launcher_state,
        closeout_payload,
        mode=announce_mode,
        deliver=deliver,
        timeout_ms=timeout_ms,
    )
    if result.get("sent") or launcher_state.get("visible_broadcast"):
        save_json(path, launcher_state)
    return result


def run_supervisor(path: Path, *, resume_mode: str | None, announce_mode: str, deliver: bool, timeout_ms: int, wait_seconds: int, registry: str | None, write: bool):
    cmd = ["python3", str(SUPERVISOR), "--launcher-state", str(path), "--announce-mode", announce_mode, "--timeout-ms", str(timeout_ms), "--wait-seconds", str(wait_seconds)]
    if registry:
        cmd.extend(["--registry", registry])
    if deliver:
        cmd.append("--deliver")
    if resume_mode and resume_mode != "none":
        cmd.extend(["--resume-mode", resume_mode])
    if write:
        cmd.append("--write")
    return run_json(cmd)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks-dir", default="tasks", help="Directory containing launcher-state JSON files (default: tasks)")
    parser.add_argument("--launcher-state", action="append", help="Explicit launcher-state path(s); overrides --tasks-dir auto-discovery when provided")
    parser.add_argument(
        "--announce-mode",
        choices=["auto", "chat-send", "mock", "none"],
        default="auto",
        help="Visible broadcast mode for pending progress / closeout and supervisor outcomes (default: auto)",
    )
    parser.add_argument("--deliver", action="store_true", help="Allow delivered broadcast into the parent session (default: false in CLI, true under auto mode)")
    parser.add_argument(
        "--resume-mode",
        choices=["chat-send", "mock", "none"],
        default="chat-send",
        help="When orphaned tasks are found, how to resume them (default: chat-send)",
    )
    parser.add_argument("--timeout-ms", type=int, default=15000, help="chat.send timeoutMs")
    parser.add_argument("--wait-seconds", type=int, default=15, help="Seconds to wait for a visible child session")
    parser.add_argument("--registry", help="Override subagent runs registry path")
    parser.add_argument("--write", action="store_true", help="Persist supervisor / broadcast state updates")
    args = parser.parse_args()

    announce_deliver = True if args.announce_mode == "auto" else bool(args.deliver)
    if args.launcher_state:
        launcher_paths = [Path(item).resolve() for item in args.launcher_state]
    else:
        launcher_paths = discover_launcher_states(Path(args.tasks_dir).resolve())

    results = []
    scanned = 0
    for path in launcher_paths:
        if not path.exists():
            results.append({"launcher_state_path": str(path), "skipped": True, "reason": "launcher-state missing"})
            continue
        payload = load_json(path)
        if not is_subagent_launcher(payload):
            results.append({"launcher_state_path": str(path), "skipped": True, "reason": "runtime is not subagent"})
            continue

        scanned += 1
        closeout_payload = payload.get("closeout") or {}
        if closeout_payload.get("closed_out"):
            runtime_result = reconcile_runtime_registry(
                payload,
                registry=args.registry,
                final_message_timestamp=closeout_payload.get("child_result_final_message_timestamp"),
                write=args.write,
            )
            payload["runtime_consistency"] = runtime_result
            surface_result = build_surface_consistency(payload, runtime_consistency=runtime_result)
            closeout_result = maybe_announce_closeout(
                path,
                payload,
                announce_mode=args.announce_mode,
                deliver=announce_deliver,
                timeout_ms=args.timeout_ms,
            )
            surface_result = build_surface_consistency(
                payload,
                runtime_consistency=runtime_result,
                closeout_broadcast=closeout_result,
            )
            if args.write:
                save_json(path, payload)
            results.append(
                {
                    "launcher_state_path": str(path),
                    "selected_title": payload.get("selected_title") or ((payload.get("handoff_packet") or {}).get("title")),
                    "closeout_broadcast": closeout_result,
                    "runtime_consistency": runtime_result,
                    "surface_consistency": surface_result,
                    "supervisor": {
                        "decision": "no_op",
                        "reason": "task already closed out",
                    },
                }
            )
            continue

        supervisor_result = run_supervisor(
            path,
            resume_mode=args.resume_mode,
            announce_mode=args.announce_mode,
            deliver=announce_deliver,
            timeout_ms=args.timeout_ms,
            wait_seconds=args.wait_seconds,
            registry=args.registry,
            write=args.write,
        )
        if args.write:
            payload = load_json(path)
        supervisor_reason = str(supervisor_result.get("reason") or "")
        active_noop = supervisor_result.get("decision") == "no_op" and "active subagents" in supervisor_reason
        progress_result = maybe_announce_progress(
            path,
            payload,
            announce_mode=args.announce_mode,
            deliver=announce_deliver,
            timeout_ms=args.timeout_ms,
            allow_repeat=active_noop,
            repeat_mode="heartbeat_stale",
        )
        results.append(
            {
                "launcher_state_path": str(path),
                "selected_title": payload.get("selected_title") or ((payload.get("handoff_packet") or {}).get("title")),
                "progress_broadcast": progress_result,
                "closeout_broadcast": {"ok": True, "sent": False, "reason": "task not closed out"},
                "supervisor": {
                    "decision": supervisor_result.get("decision"),
                    "reason": supervisor_result.get("reason"),
                    "active_subagents": supervisor_result.get("active_subagents"),
                    "broadcast": supervisor_result.get("broadcast"),
                    "resumed": supervisor_result.get("resumed"),
                },
            }
        )

    summary = {
        "ok": True,
        "heartbeat_bridge_version": HEARTBEAT_BRIDGE_VERSION,
        "tasks_dir": str(Path(args.tasks_dir).resolve()),
        "scanned": scanned,
        "announce_mode": args.announce_mode,
        "deliver": announce_deliver,
        "resume_mode": args.resume_mode,
        "results": results,
        "counts": {
            "progress_sent": sum(1 for item in results if ((item.get("progress_broadcast") or {}).get("sent"))),
            "closeout_sent": sum(1 for item in results if ((item.get("closeout_broadcast") or {}).get("sent"))),
            "runtime_reconciled": sum(1 for item in results if ((item.get("runtime_consistency") or {}).get("result")) == "reconciled"),
            "resumed": sum(1 for item in results if ((item.get("supervisor") or {}).get("decision")) == "resume"),
            "blocked": sum(1 for item in results if ((item.get("supervisor") or {}).get("decision")) == "blocked"),
            "active_noop": sum(
                1
                for item in results
                if ((item.get("supervisor") or {}).get("decision")) == "no_op"
                and "active subagents" in str((item.get("supervisor") or {}).get("reason") or "")
            ),
            "closed_out_noop": sum(
                1
                for item in results
                if ((item.get("supervisor") or {}).get("decision")) == "no_op"
                and "closed out" in str((item.get("supervisor") or {}).get("reason") or "")
            ),
        },
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
