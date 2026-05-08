#!/usr/bin/env python3
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "run_skill_catalog_refresh.py"


def run_json(cmd, *, cwd=None, env=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    return json.loads(proc.stdout)


def write_sessions(home: Path, agent_name: str, resolved_skill_names: list[str] | None):
    session_dir = home / ".openclaw" / "agents" / f"{agent_name}-agent" / "sessions"
    session_dir.mkdir(parents=True, exist_ok=True)
    session_key = f"agent:{agent_name}-agent:main"
    if resolved_skill_names is None:
        return session_key, session_dir / "sessions.json"
    payload = {
        "sessions": {
            session_key: {
                "updatedAt": 1774242602346,
                "skillsSnapshot": {
                    "version": 1,
                    "resolvedSkills": [{"name": name} for name in resolved_skill_names],
                },
            }
        }
    }
    path = session_dir / "sessions.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return session_key, path


def main():
    temp_root = Path(tempfile.mkdtemp(prefix="catalog-refresh-smoke-"))
    home = temp_root / "home"
    home.mkdir(parents=True, exist_ok=True)

    workspace_visible = temp_root / "workspace-alpha-agent"
    workspace_stale = temp_root / "workspace-beta-agent"
    workspace_no_main = temp_root / "workspace-gamma-agent"
    for workspace in [workspace_visible, workspace_stale, workspace_no_main]:
        workspace.mkdir(parents=True, exist_ok=True)

    write_sessions(home, "alpha", ["orchestration-frontdoor", "other-skill"])
    write_sessions(home, "beta", ["other-skill"])
    write_sessions(home, "gamma", None)

    env = os.environ.copy()
    env["HOME"] = str(home)

    result = run_json(
        [
            "python3",
            str(RUNNER),
            str(workspace_visible),
            str(workspace_stale),
            str(workspace_no_main),
            "--force",
            "--touch-skill-md",
        ],
        cwd=temp_root,
        env=env,
    )

    if not result.get("refresh_contract"):
        raise RuntimeError(f"missing refresh_contract in helper output: {json.dumps(result, ensure_ascii=False, indent=2)}")
    contract = result["refresh_contract"]
    if contract.get("same_turn_hot_swap") is not False:
        raise RuntimeError(f"same-turn hot swap must remain disabled: {json.dumps(result, ensure_ascii=False, indent=2)}")

    statuses = {item.get("agent_short"): (item.get("session_snapshot") or {}).get("status") for item in result.get("workspaces", [])}
    expected = {
        "alpha": "visible",
        "beta": "stale_until_next_turn",
        "gamma": "no_main_session",
    }
    if statuses != expected:
        raise RuntimeError(f"unexpected snapshot states: expected {expected}, got {statuses}; full={json.dumps(result, ensure_ascii=False, indent=2)}")

    beta = next(item for item in result.get("workspaces", []) if item.get("agent_short") == "beta")
    beta_snapshot = beta.get("session_snapshot") or {}
    if beta_snapshot.get("next_turn_required") is not True:
        raise RuntimeError(f"stale workspace should require next turn: {json.dumps(beta_snapshot, ensure_ascii=False, indent=2)}")
    if "same-turn hot swap" not in str(beta_snapshot.get("verification_path") or ""):
        raise RuntimeError(f"verification path should document same-turn boundary: {json.dumps(beta_snapshot, ensure_ascii=False, indent=2)}")

    print(
        json.dumps(
            {
                "ok": True,
                "catalog_refresh_version": result.get("catalog_refresh_version"),
                "refresh_contract_version": contract.get("contract_version"),
                "statuses": statuses,
                "temp_root": str(temp_root),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
