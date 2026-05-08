#!/usr/bin/env bash
set -euo pipefail

OPENCLAW_ROOT="/root/.openclaw"
CONFIG_PATH="$OPENCLAW_ROOT/openclaw.json"
JOBS_PATH="$OPENCLAW_ROOT/cron/jobs.json"

usage() {
  cat <<'EOF'
Usage:
  switch-default-model.sh minimax [--no-restart]
  switch-default-model.sh openrouter-free [--no-restart]
  switch-default-model.sh mimo-flash [--no-restart]
  switch-default-model.sh aicy-mini [--no-restart]

Presets:
  minimax          -> minimax/MiniMax-M2.7-highspeed
  openrouter-free  -> openrouter/minimax/minimax-m2.5:free
  mimo-flash       -> openrouter/xiaomi/mimo-v2-flash
  aicy-mini        -> aicypro/gpt-5.4-mini
EOF
}

if [[ $# -lt 1 || $# -gt 2 ]]; then
  usage
  exit 1
fi

PRESET="$1"
RESTART="yes"
if [[ "${2:-}" == "--no-restart" ]]; then
  RESTART="no"
elif [[ $# -eq 2 ]]; then
  usage
  exit 1
fi

case "$PRESET" in
  minimax)
    TARGET_MODEL="minimax/MiniMax-M2.7-highspeed"
    TARGET_ALIAS="MiniMax-M2.7-highspeed"
    ;;
  openrouter-free)
    TARGET_MODEL="openrouter/minimax/minimax-m2.5:free"
    TARGET_ALIAS=""
    ;;
  mimo-flash)
    TARGET_MODEL="openrouter/xiaomi/mimo-v2-flash"
    TARGET_ALIAS="MIMO V2 Flash"
    ;;
  aicy-mini)
    TARGET_MODEL="aicypro/gpt-5.4-mini"
    TARGET_ALIAS="aicy-gpt-5.4-mini"
    ;;
  *)
    echo "Unknown preset: $PRESET" >&2
    usage
    exit 1
    ;;
esac

node - "$CONFIG_PATH" "$JOBS_PATH" "$TARGET_MODEL" "$TARGET_ALIAS" <<'EOF'
const fs = require("fs");

const [configPath, jobsPath, targetModel, targetAlias] = process.argv.slice(2);
const now = new Date().toISOString();
const stamp = now.replace(/[:.]/g, "-");

function readJson(path) {
  return JSON.parse(fs.readFileSync(path, "utf8"));
}

function writeJson(path, data) {
  fs.writeFileSync(path, `${JSON.stringify(data, null, 2)}\n`);
}

function backup(path) {
  fs.copyFileSync(path, `${path}.backup-switch-${stamp}`);
}

backup(configPath);
backup(jobsPath);

const config = readJson(configPath);
config.meta = { ...(config.meta || {}), lastTouchedAt: now };
config.agents = config.agents || {};
config.agents.defaults = config.agents.defaults || {};
config.agents.defaults.model = config.agents.defaults.model || {};
config.agents.defaults.models = config.agents.defaults.models || {};
config.agents.defaults.model.primary = targetModel;
if (!config.agents.defaults.models[targetModel]) {
  config.agents.defaults.models[targetModel] = targetAlias ? { alias: targetAlias } : {};
}
if (Array.isArray(config.agents.list)) {
  for (const agent of config.agents.list) {
    agent.model = agent.model || {};
    agent.model.primary = targetModel;
  }
}
writeJson(configPath, config);

const jobs = readJson(jobsPath);
let updatedJobs = 0;
for (const job of Array.isArray(jobs.jobs) ? jobs.jobs : []) {
  if (!job || typeof job !== "object") continue;
  if (!job.payload || typeof job.payload !== "object") continue;
  if (job.payload.kind !== "agentTurn") continue;
  job.payload.model = targetModel;
  updatedJobs += 1;
}
writeJson(jobsPath, jobs);

console.log(JSON.stringify({
  targetModel,
  updatedAgents: Array.isArray(config.agents.list) ? config.agents.list.length : 0,
  updatedJobs
}, null, 2));
EOF

if [[ "$RESTART" == "yes" ]]; then
  systemctl restart openclaw.service
  systemctl is-active openclaw.service
fi
