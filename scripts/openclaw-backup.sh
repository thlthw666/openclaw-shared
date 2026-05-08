#!/usr/bin/env bash
set -euo pipefail

ENV_FILE="/root/.openclaw/backup.env"
MANIFEST_ROOT="/root/.openclaw/backup-manifests"
MANIFEST_DIR="$MANIFEST_ROOT/latest"

if [[ ! -f "$ENV_FILE" ]]; then
  echo "Missing $ENV_FILE" >&2
  exit 1
fi

# shellcheck source=/dev/null
source "$ENV_FILE"

export AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_DEFAULT_REGION
export RESTIC_REPOSITORY RESTIC_PASSWORD_FILE RESTIC_CACHE_DIR

mkdir -p "$RESTIC_CACHE_DIR"

append_glob_targets() {
  local pattern="$1"
  compgen -G "$pattern" > /dev/null || return 0
  while IFS= read -r match; do
    TARGETS+=("$match")
  done < <(compgen -G "$pattern" | sort -u)
}

generate_manifests() {
  mkdir -p "$MANIFEST_DIR"
  rm -rf "$MANIFEST_DIR"/*

  python3 - <<'PY' > "$MANIFEST_DIR/system-info.json"
import json, os, platform, socket, subprocess

def out(cmd):
    try:
        return subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return ""

payload = {
    "generated_at": out(["date", "-Iseconds"]),
    "hostname": socket.gethostname(),
    "platform": platform.platform(),
    "kernel": platform.release(),
    "python3": out(["python3", "--version"]),
    "node": out(["node", "-v"]),
    "npm": out(["npm", "-v"]),
    "openclaw": out(["openclaw", "--version"]),
}
print(json.dumps(payload, ensure_ascii=False, indent=2))
PY

  if command -v npm >/dev/null 2>&1; then
    npm ls -g --depth=0 --json > "$MANIFEST_DIR/global-npm.json" 2>/dev/null || echo '{"error":"npm ls failed"}' > "$MANIFEST_DIR/global-npm.json"
  fi

  if command -v pip >/dev/null 2>&1; then
    pip freeze > "$MANIFEST_DIR/pip-freeze.txt" 2>/dev/null || true
  elif command -v python3 >/dev/null 2>&1; then
    python3 -m pip freeze > "$MANIFEST_DIR/pip-freeze.txt" 2>/dev/null || true
  fi

  if command -v apt-mark >/dev/null 2>&1; then
    apt-mark showmanual > "$MANIFEST_DIR/apt-manual.txt" 2>/dev/null || true
  fi

  if command -v systemctl >/dev/null 2>&1; then
    systemctl list-unit-files 'openclaw*' --no-pager > "$MANIFEST_DIR/systemd-openclaw-unit-files.txt" 2>/dev/null || true
    systemctl list-timers --all --no-pager | grep -E 'openclaw|backup' > "$MANIFEST_DIR/systemd-openclaw-timers.txt" 2>/dev/null || true
  fi

  if command -v docker >/dev/null 2>&1; then
    docker ps -a > "$MANIFEST_DIR/docker-ps.txt" 2>/dev/null || true
    docker images > "$MANIFEST_DIR/docker-images.txt" 2>/dev/null || true
    docker volume ls > "$MANIFEST_DIR/docker-volumes.txt" 2>/dev/null || true
    docker system df -v > "$MANIFEST_DIR/docker-system-df.txt" 2>/dev/null || true
  fi
}

mkdir -p "$RESTIC_CACHE_DIR"
generate_manifests

if ! restic cat config >/dev/null 2>&1; then
  echo "[backup] initializing restic repository..."
  restic init
fi

TARGETS=(/root/.openclaw)
append_glob_targets '/etc/systemd/system/openclaw*.service'
append_glob_targets '/etc/systemd/system/openclaw*.timer'
append_glob_targets '/root/.config/systemd/user/*openclaw*'

restic backup "${TARGETS[@]}" \
  --host "$(hostname)" \
  --tag openclaw \
  --exclude '/root/.openclaw/extensions/**/node_modules' \
  --exclude '/root/.openclaw/logs/*.log'

restic forget --keep-daily 7 --keep-weekly 5 --keep-monthly 12 --prune
restic snapshots --compact
