#!/usr/bin/env bash
set -euo pipefail

ENV_FILE="/root/.openclaw/backup.env"
SNAPSHOT="latest"
TARGET=""

usage() {
  cat <<'EOF'
Usage: openclaw-restore.sh [--snapshot <id|latest>] --target <restore-dir>

Restore an OpenClaw restic snapshot into a target directory.
The target must be explicit; this script will not restore directly to /.

Examples:
  /root/.openclaw/scripts/openclaw-restore.sh --target /tmp/openclaw-restore
  /root/.openclaw/scripts/openclaw-restore.sh --snapshot 37cc819b --target /srv/restore/openclaw
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --snapshot)
      SNAPSHOT="${2:-}"
      shift 2
      ;;
    --target)
      TARGET="${2:-}"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if [[ -z "$TARGET" ]]; then
  echo "--target is required" >&2
  usage >&2
  exit 1
fi

if [[ "$TARGET" == "/" ]]; then
  echo "Refusing to restore directly into / ; restore into a staging directory first." >&2
  exit 1
fi

if [[ ! -f "$ENV_FILE" ]]; then
  echo "Missing $ENV_FILE" >&2
  exit 1
fi

# shellcheck source=/dev/null
source "$ENV_FILE"

export AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_DEFAULT_REGION
export RESTIC_REPOSITORY RESTIC_PASSWORD_FILE RESTIC_CACHE_DIR

mkdir -p "$RESTIC_CACHE_DIR" "$TARGET"

restic restore "$SNAPSHOT" --target "$TARGET"

echo
echo "[restore] snapshot restored into: $TARGET"
echo "[restore] next steps:"
echo "  1. Inspect restored files under $TARGET/root/.openclaw and $TARGET/etc/systemd/system"
echo "  2. Reinstall runtime dependencies using manifests under $TARGET/root/.openclaw/backup-manifests/latest"
echo "  3. If promoting to live system: copy files into place, then run:"
echo "       systemctl daemon-reload"
echo "       systemctl enable --now openclaw.service"
echo "       systemctl enable --now openclaw-backup.timer openclaw-trigger.timer || true"
