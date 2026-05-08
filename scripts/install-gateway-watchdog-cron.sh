#!/usr/bin/env bash
set -euo pipefail

TMP_CRON="$(mktemp)"

cleanup() {
  rm -f "$TMP_CRON"
}
trap cleanup EXIT

crontab -l 2>/dev/null > "$TMP_CRON" || true

python3 - "$TMP_CRON" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
lines = path.read_text().splitlines()
filtered = []
skip_next_blank = False

legacy_exact = {
    "# OpenClaw 记忆管理定时任务",
    "# 配置日期: 2026-02-16",
    "# 编辑后运行: crontab ~/.openclaw-crontab",
    "# ========== 环境变量 ==========",
    "# Python 环境",
    "# ========== 每日维护任务 ==========",
    "# 每天凌晨 2:00 运行记忆维护",
    "# ========== 每周审查任务 ==========",
    "# 每周日凌晨 3:00 进行深度审查",
    "# ========== 日志轮转 ==========",
    "# 每天凌晨 2:30 轮转记忆日志，保留最近30天",
    "# 每周一凌晨 3:30 轮转周报日志",
    "HOME=/home/node",
    "PYTHONPATH=/home/node/.openclaw/workspace/skills",
    "WORKSPACE_DIR=/home/node/.openclaw/workspace",
    "LOG_LEVEL=INFO",
}

legacy_substrings = (
    "/home/node/.openclaw/workspace",
    "/home/node/.openclaw/kimi-proxy.mjs",
    "/home/node/.openclaw/kimi-proxy.log",
)

for line in lines:
    stripped = line.strip()
    is_legacy = stripped in legacy_exact or any(token in line for token in legacy_substrings)

    if is_legacy:
      skip_next_blank = True
      continue

    if skip_next_blank and not stripped:
      continue

    skip_next_blank = False
    filtered.append(line)

path.write_text("\n".join(filtered).rstrip() + "\n")
PY

sed -i '/# BEGIN OPENCLAW_GATEWAY_WATCHDOG/,/# END OPENCLAW_GATEWAY_WATCHDOG/d' "$TMP_CRON"
sed -i '/^SHELL=\/bin\/bash$/d' "$TMP_CRON"
sed -i '/^PATH=\/usr\/local\/sbin:\/usr\/local\/bin:\/usr\/sbin:\/usr\/bin:\/sbin:\/bin$/d' "$TMP_CRON"

cat >> "$TMP_CRON" <<'EOF'
SHELL=/bin/bash
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
# BEGIN OPENCLAW_GATEWAY_WATCHDOG
HOME=/root
@reboot /root/.openclaw/scripts/gateway-watchdog.sh reboot >> /root/.openclaw/logs/gateway-watchdog.log 2>&1
* * * * * /root/.openclaw/scripts/gateway-watchdog.sh cron >> /root/.openclaw/logs/gateway-watchdog.log 2>&1
# END OPENCLAW_GATEWAY_WATCHDOG
EOF

crontab "$TMP_CRON"
echo "Installed OpenClaw gateway watchdog cron entries."
