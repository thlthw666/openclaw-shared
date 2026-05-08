#!/usr/bin/env bash
set -euo pipefail

OPENCLAW_ROOT="${OPENCLAW_ROOT:-/root/.openclaw}"
CONFIG_PATH="${OPENCLAW_ROOT}/openclaw.json"
LOG_DIR="${OPENCLAW_ROOT}/logs"
SUPERVISOR_DIR="${OPENCLAW_ROOT}/gateway-supervisor"
KNOWN_GOOD_CONFIG="${SUPERVISOR_DIR}/last-known-good-openclaw.json"
KNOWN_GOOD_META="${SUPERVISOR_DIR}/last-known-good-meta.txt"
RUNTIME_LOG="${SUPERVISOR_DIR}/gateway-runtime.log"
WATCHDOG_LOG="${LOG_DIR}/gateway-watchdog.log"
LOCK_FILE="/tmp/openclaw-gateway-watchdog.lock"
PORT="${OPENCLAW_GATEWAY_PORT:-18789}"
START_TIMEOUT_SECONDS="${OPENCLAW_GATEWAY_START_TIMEOUT_SECONDS:-45}"
REASON="${1:-manual}"

mkdir -p "$LOG_DIR" "$SUPERVISOR_DIR"
touch "$WATCHDOG_LOG" "$RUNTIME_LOG"

exec 9>"$LOCK_FILE"
if ! flock -n 9; then
  exit 0
fi

export HOME="${HOME:-/root}"
export PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:${PATH:-}"

log() {
  local line
  line="$(printf '%s [gateway-watchdog] %s' "$(date '+%Y-%m-%d %H:%M:%S')" "$*")"
  printf '%s\n' "$line" >> "$WATCHDOG_LOG"
  if [[ -t 1 ]]; then
    printf '%s\n' "$line"
  fi
}

run_gateway_status() {
  timeout 30s openclaw gateway status 2>&1 || true
}

gateway_http_ok() {
  curl -fsS --max-time 5 "http://127.0.0.1:${PORT}/" >/dev/null 2>&1
}

config_is_valid() {
  local output
  output="$(run_gateway_status)"

  if grep -q 'Invalid config at ' <<<"$output"; then
    log "config validation failed: $(tr '\n' ' ' <<<"$output" | sed 's/  */ /g')"
    return 1
  fi

  return 0
}

snapshot_known_good() {
  if ! config_is_valid; then
    return 1
  fi

  if [[ ! -f "$KNOWN_GOOD_CONFIG" ]] || ! cmp -s "$CONFIG_PATH" "$KNOWN_GOOD_CONFIG"; then
    cp "$CONFIG_PATH" "$KNOWN_GOOD_CONFIG"
    {
      printf 'saved_at=%s\n' "$(date -Iseconds)"
      printf 'source=%s\n' "$CONFIG_PATH"
      printf 'sha256=%s\n' "$(sha256sum "$CONFIG_PATH" | awk '{print $1}')"
      printf 'reason=%s\n' "$REASON"
    } > "$KNOWN_GOOD_META"
    log "saved new last-known-good config snapshot"
  fi
}

latest_backup_candidate() {
  find "$OPENCLAW_ROOT" -maxdepth 1 -type f \
    \( -name 'openclaw.json.backup*' -o -name 'openclaw.json.bak*' -o -name 'openclaw.json.pre-*' -o -name 'openclaw.json.after_*' \) \
    -printf '%T@ %p\n' 2>/dev/null | sort -nr | awk 'NR==1 {print $2}'
}

restore_known_good() {
  local restore_from=""

  if [[ -f "$KNOWN_GOOD_CONFIG" ]]; then
    restore_from="$KNOWN_GOOD_CONFIG"
  else
    restore_from="$(latest_backup_candidate || true)"
  fi

  if [[ -z "$restore_from" || ! -f "$restore_from" ]]; then
    log "rollback requested but no known-good config snapshot is available"
    return 1
  fi

  cp "$restore_from" "$CONFIG_PATH"
  chmod 600 "$CONFIG_PATH" 2>/dev/null || true
  log "restored config from $restore_from"
  return 0
}

list_gateway_pids() {
  pgrep -af 'openclaw gateway' | grep -v 'gateway status' | grep -v 'gateway stop' | awk '{print $1}' || true
}

stop_gateway_processes() {
  mapfile -t pids < <(list_gateway_pids)

  if [[ "${#pids[@]}" -eq 0 ]]; then
    return 0
  fi

  log "stopping existing gateway processes: ${pids[*]}"
  kill "${pids[@]}" 2>/dev/null || true
  sleep 3

  mapfile -t pids < <(list_gateway_pids)
  if [[ "${#pids[@]}" -gt 0 ]]; then
    log "forcing remaining gateway processes to exit: ${pids[*]}"
    kill -9 "${pids[@]}" 2>/dev/null || true
  fi
}

start_gateway() {
  log "starting openclaw gateway (reason=${REASON})"
  nohup openclaw gateway >>"$RUNTIME_LOG" 2>&1 &
  disown || true
}

wait_for_gateway() {
  local attempt
  local status_output

  for ((attempt = 1; attempt <= START_TIMEOUT_SECONDS; attempt++)); do
    sleep 1

    if ! gateway_http_ok; then
      continue
    fi

    status_output="$(run_gateway_status)"
    if grep -q 'RPC probe: ok' <<<"$status_output"; then
      log "gateway became healthy after ${attempt}s"
      return 0
    fi
  done

  return 1
}

ensure_gateway() {
  # Only an explicitly invalid config triggers rollback. A valid new model config
  # may temporarily have the gateway down during restart; in that case we preserve
  # the current file and only retry startup until it becomes healthy.
  if ! config_is_valid; then
    log "current config is invalid; attempting automatic rollback"
    restore_known_good || return 1

    if ! config_is_valid; then
      log "rollback config is still invalid; refusing to restart gateway"
      return 1
    fi
  fi

  if gateway_http_ok; then
    local status_output
    status_output="$(run_gateway_status)"
    if grep -q 'RPC probe: ok' <<<"$status_output"; then
      snapshot_known_good || true
      log "gateway already healthy"
      return 0
    fi
  fi

  stop_gateway_processes
  start_gateway

  if wait_for_gateway; then
    snapshot_known_good || true
    return 0
  fi

  log "gateway failed to become healthy within ${START_TIMEOUT_SECONDS}s"
  return 1
}

case "${REASON}" in
  snapshot-only)
    snapshot_known_good
    ;;
  validate)
    if config_is_valid; then
      echo "valid"
    else
      echo "invalid"
      exit 1
    fi
    ;;
  *)
    ensure_gateway
    ;;
esac
