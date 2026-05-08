#!/usr/bin/env bash
set -euo pipefail

SERVICE_NAME="${OPENCLAW_GATEWAY_SERVICE:-openclaw-gateway.service}"
PORT="${OPENCLAW_GATEWAY_PORT:-18789}"
LOG_FILE="${OPENCLAW_WATCHDOG_LOG:-/root/.openclaw/logs/gateway-systemd-watchdog.log}"
STATE_FILE="${OPENCLAW_WATCHDOG_STATE:-/root/.openclaw/logs/gateway-systemd-watchdog.state}"
LOCK_FILE="${OPENCLAW_WATCHDOG_LOCK:-/tmp/openclaw-gateway-systemd-watchdog.lock}"

CURL_TIMEOUT_SECONDS="${OPENCLAW_WATCHDOG_CURL_TIMEOUT_SECONDS:-15}"
START_TIMEOUT_SECONDS="${OPENCLAW_WATCHDOG_START_TIMEOUT_SECONDS:-90}"
STUCK_WINDOW_SECONDS="${OPENCLAW_WATCHDOG_STUCK_WINDOW_SECONDS:-240}"
STUCK_COUNT_THRESHOLD="${OPENCLAW_WATCHDOG_STUCK_COUNT_THRESHOLD:-3}"
STUCK_AGE_THRESHOLD_SECONDS="${OPENCLAW_WATCHDOG_STUCK_AGE_THRESHOLD_SECONDS:-180}"
RESTART_COOLDOWN_SECONDS="${OPENCLAW_WATCHDOG_RESTART_COOLDOWN_SECONDS:-300}"
HTTP_FAILURE_THRESHOLD="${OPENCLAW_WATCHDOG_HTTP_FAILURE_THRESHOLD:-3}"

mkdir -p "$(dirname "$LOG_FILE")"
touch "$LOG_FILE"

exec 9>"$LOCK_FILE"
if ! flock -n 9; then
  exit 0
fi

LAST_RESTART_EPOCH=0
LAST_RESTART_REASON=""
HTTP_FAILURE_STREAK=0

log() {
  local line
  line="$(printf '%s [gateway-systemd-watchdog] %s' "$(date '+%Y-%m-%d %H:%M:%S')" "$*")"
  printf '%s\n' "$line" >> "$LOG_FILE"
}

load_state() {
  if [[ -f "$STATE_FILE" ]]; then
    # shellcheck disable=SC1090
    source "$STATE_FILE"
  fi
}

save_state() {
  cat >"$STATE_FILE" <<EOF
LAST_RESTART_EPOCH=${LAST_RESTART_EPOCH}
LAST_RESTART_REASON=${LAST_RESTART_REASON@Q}
HTTP_FAILURE_STREAK=${HTTP_FAILURE_STREAK}
EOF
}

service_is_active() {
  systemctl is-active --quiet "$SERVICE_NAME"
}

http_probe_ok() {
  curl -fsS --max-time "$CURL_TIMEOUT_SECONDS" "http://127.0.0.1:${PORT}/" >/dev/null 2>&1
}

collect_stuck_stats() {
  journalctl -u "$SERVICE_NAME" --since "-${STUCK_WINDOW_SECONDS} seconds" --no-pager 2>/dev/null \
    | awk '
      /\[diagnostic\] stuck session:/ {
        session_key = ""
        for (i = 1; i <= NF; i++) {
          if ($i ~ /^sessionKey=/) {
            session_key = $i
            sub(/^sessionKey=/, "", session_key)
          } else if ($i ~ /^sessionId=/ && session_key == "") {
            session_key = $i
            sub(/^sessionId=/, "", session_key)
          }
          if ($i ~ /^age=/) {
            value = $i
            sub(/^age=/, "", value)
            sub(/s$/, "", value)
            if (value + 0 > max_age) {
              max_age = value + 0
            }
          }
        }
        if (session_key == "") session_key = "__unknown__:" NR
        seen[session_key] = 1
      }
      END {
        count = 0
        for (key in seen) count += 1
        printf "%d %d\n", count, max_age
      }
    '
}

restart_allowed() {
  local now
  now="$(date +%s)"

  if (( now - LAST_RESTART_EPOCH < RESTART_COOLDOWN_SECONDS )); then
    log "restart suppressed by cooldown (${LAST_RESTART_REASON}, $((now - LAST_RESTART_EPOCH))s ago)"
    return 1
  fi

  return 0
}

cooldown_active() {
  local now
  now="$(date +%s)"
  (( now - LAST_RESTART_EPOCH < RESTART_COOLDOWN_SECONDS ))
}

repair_invalid_config_if_needed() {
  local status_file
  status_file="$(mktemp)"

  if /usr/bin/openclaw status >"$status_file" 2>&1; then
    rm -f "$status_file"
    return 1
  fi

  if ! grep -Eq 'Config invalid|Invalid config at ' "$status_file"; then
    rm -f "$status_file"
    return 1
  fi

  log "detected invalid config while ${SERVICE_NAME} is unhealthy; running openclaw doctor --fix"
  if OPENCLAW_SERVICE_REPAIR_POLICY=external /usr/bin/openclaw doctor --fix >>"$LOG_FILE" 2>&1; then
    log "doctor repair completed"
    rm -f "$status_file"
    return 0
  fi

  log "doctor repair failed"
  rm -f "$status_file"
  return 1
}

wait_until_healthy() {
  local attempt

  for ((attempt = 1; attempt <= START_TIMEOUT_SECONDS; attempt++)); do
    sleep 1
    if service_is_active && http_probe_ok; then
      return 0
    fi
  done

  return 1
}

restart_service() {
  local reason="$1"

  if ! restart_allowed; then
    return 1
  fi

  log "restarting ${SERVICE_NAME} (reason=${reason})"
  systemctl restart "$SERVICE_NAME"

  LAST_RESTART_EPOCH="$(date +%s)"
  LAST_RESTART_REASON="$reason"
  HTTP_FAILURE_STREAK=0
  save_state

  if wait_until_healthy; then
    log "${SERVICE_NAME} recovered after restart"
    return 0
  fi

  log "${SERVICE_NAME} did not become healthy within ${START_TIMEOUT_SECONDS}s after restart"
  return 1
}

main() {
  local reason=""
  local stuck_stats=""
  local stuck_count=0
  local stuck_max_age=0

  load_state

  if ! service_is_active; then
    HTTP_FAILURE_STREAK=0
    reason="systemd-inactive"
  elif ! http_probe_ok; then
    HTTP_FAILURE_STREAK=$((HTTP_FAILURE_STREAK + 1))
    save_state
    if (( HTTP_FAILURE_STREAK >= HTTP_FAILURE_THRESHOLD )); then
      reason="http-probe-failed streak=${HTTP_FAILURE_STREAK}"
    else
      log "http probe failed (${HTTP_FAILURE_STREAK}/${HTTP_FAILURE_THRESHOLD}); waiting for consecutive failures before restart"
      exit 0
    fi
  else
    if (( HTTP_FAILURE_STREAK > 0 )); then
      HTTP_FAILURE_STREAK=0
      save_state
    fi
    if cooldown_active; then
      log "healthy (restart cooldown active)"
      exit 0
    fi

    stuck_stats="$(collect_stuck_stats)"
    read -r stuck_count stuck_max_age <<<"$stuck_stats"
    if (( stuck_count >= STUCK_COUNT_THRESHOLD && stuck_max_age >= STUCK_AGE_THRESHOLD_SECONDS )); then
      reason="persistent-stuck-sessions count=${stuck_count} max_age=${stuck_max_age}s"
    fi
  fi

  if [[ -z "$reason" ]]; then
    log "healthy"
    exit 0
  fi

  if [[ "$reason" == "systemd-inactive" || "$reason" == http-probe-failed* ]]; then
    if repair_invalid_config_if_needed; then
      sleep 2
      if service_is_active && http_probe_ok; then
        log "${SERVICE_NAME} recovered after doctor repair"
        exit 0
      fi
      reason="${reason}+config-repaired"
    fi
  fi

  if restart_service "$reason"; then
    exit 0
  fi

  log "unhealthy but restart was not performed (reason=${reason})"
  exit 0
}

main "$@"
