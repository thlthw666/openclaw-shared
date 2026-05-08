#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILES_DIR = ROOT / "profiles"


class ProfileError(ValueError):
    pass


def resolve_profile_path(profile_ref: str | None):
    if not profile_ref:
        return None
    candidate = Path(profile_ref)
    if candidate.exists():
        return candidate.resolve()
    named = PROFILES_DIR / f"{profile_ref}.json"
    if named.exists():
        return named.resolve()
    raise ProfileError(f"profile not found: {profile_ref}")


def load_profile(profile_ref: str | None):
    path = resolve_profile_path(profile_ref)
    if path is None:
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _semantic_target_name(profile: dict, semantic: str):
    target_files = profile.get("target_files", {})
    value = target_files.get(semantic)
    if not value:
        raise ProfileError(f"profile missing target_files.{semantic}")
    return value


def decide_target_file_with_profile(task_class: str, runtime: str, profile: dict):
    rules = profile.get("mapping_rules", {})
    queue_file = _semantic_target_name(profile, "queue")
    runtime_file = _semantic_target_name(profile, "runtime")

    if runtime == "cron" and rules.get("runtime_equals_cron") == "runtime":
        return runtime_file
    if task_class in {"inspection", "reminder"} and runtime in {"cron", "subagent"}:
        if rules.get("inspection_or_reminder_with_subagent") == "runtime":
            return runtime_file
    return runtime_file if rules.get("default_target") == "runtime" else queue_file


def build_allowed_files(profile: dict):
    target_files = profile.get("target_files", {})
    sections = profile.get("sections", {})
    return {
        target_files["queue"]: set(sections.get("queue", [])),
        target_files["runtime"]: set(sections.get("runtime", [])),
    }


def infer_section_with_profile(status: str, target_file: str, profile: dict):
    status = (status or "").strip().lower()
    section_names = profile.get("section_names", {})
    target_files = profile.get("target_files", {})
    rules = profile.get("status_to_section", {})

    if target_file == target_files.get("runtime"):
        runtime_rules = rules.get("runtime", {})
        runtime_names = section_names.get("runtime", {})
        if status in runtime_rules.get("inactive", []):
            return runtime_names.get("inactive")
        if status in runtime_rules.get("archived", []):
            return runtime_names.get("archived")
        return runtime_rules.get("default", runtime_names.get("active"))

    queue_rules = rules.get("queue", {})
    queue_names = section_names.get("queue", {})
    if status in queue_rules.get("in_progress", []):
        return queue_names.get("in_progress")
    if status in queue_rules.get("blocked", []):
        return queue_names.get("blocked")
    if status in queue_rules.get("done", []):
        return queue_names.get("done")
    return queue_rules.get("default", queue_names.get("ready"))


def normalize_target_file_with_profile(value: str, profile: dict):
    if not isinstance(value, str):
        return value
    normalized = value.replace('\\', '/')
    norm = profile.get("normalization", {})
    placeholder = norm.get("workspace_placeholder", "<workspace>")
    if not norm.get("normalize_workspace_targets"):
        return value
    for known in norm.get("known_workspace_targets", []):
        known_norm = known.replace('\\', '/')
        if normalized.endswith('/' + known_norm) or normalized == known_norm:
            return f"{placeholder}/{known_norm}"
    return value
