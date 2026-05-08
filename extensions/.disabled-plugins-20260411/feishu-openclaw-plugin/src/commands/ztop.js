import fs from "node:fs/promises";
import path from "node:path";

const DEFAULT_TAIL_LINES = 800;
const DEFAULT_RECENT_ANOMALIES = 8;
const ANOMALY_STOP_CLASSES = new Set([
  "delivery_tail_stop",
  "delivery_failed_unlinked",
  "delivery_missing_after_agent_end",
  "agent_end_error",
  "agent_end_aborted",
  "run_error_stop",
  "run_error_stream",
  "aborted_stop",
  "token_limit_stop",
]);

function formatAge(ts) {
  if (!Number.isFinite(ts)) return "unknown";
  const diff = Math.max(0, Date.now() - ts);
  const sec = Math.floor(diff / 1000);
  if (sec < 60) return `${sec}s ago`;
  const min = Math.floor(sec / 60);
  if (min < 60) return `${min}m ago`;
  const hour = Math.floor(min / 60);
  if (hour < 24) return `${hour}h ago`;
  const day = Math.floor(hour / 24);
  return `${day}d ago`;
}

function summarizeTop(map, limit = 3) {
  return [...map.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, limit)
    .map(([key, count]) => `${key}×${count}`)
    .join(" / ") || "none";
}

async function readTailJsonl(filePath, tailLines = DEFAULT_TAIL_LINES) {
  const content = await fs.readFile(filePath, "utf8");
  const lines = content.trim().split("\n").filter(Boolean);
  return lines.slice(-tailLines).map((line) => {
    try {
      return JSON.parse(line);
    } catch {
      return null;
    }
  }).filter(Boolean);
}

function buildSummary(records) {
  const byAgent = new Map();
  const byStopClass = new Map();
  const anomalies = [];
  let latestTs = 0;

  for (const record of records) {
    const agentId = typeof record.agentId === "string" ? record.agentId : typeof record.linkedAgentId === "string" ? record.linkedAgentId : "unknown";
    const stopClass = typeof record.stopClass === "string" ? record.stopClass : "unknown";
    const ts = Number(record.ts) || 0;
    latestTs = Math.max(latestTs, ts);

    if (!byAgent.has(agentId)) {
      byAgent.set(agentId, {
        total: 0,
        anomalies: 0,
        stopClasses: new Map(),
        latestTs: 0,
      });
    }
    const agent = byAgent.get(agentId);
    agent.total += 1;
    agent.latestTs = Math.max(agent.latestTs, ts);
    agent.stopClasses.set(stopClass, (agent.stopClasses.get(stopClass) || 0) + 1);

    byStopClass.set(stopClass, (byStopClass.get(stopClass) || 0) + 1);

    if (ANOMALY_STOP_CLASSES.has(stopClass) || stopClass.startsWith("stop_reason:")) {
      agent.anomalies += 1;
      anomalies.push({
        ts,
        agentId,
        stopClass,
        kind: record.kind,
        sessionKey: record.sessionKey || record.linkedSessionKey,
        error: record.error,
        accountId: record.accountId,
      });
    }
  }

  anomalies.sort((a, b) => b.ts - a.ts);
  return { byAgent, byStopClass, anomalies, latestTs, total: records.length };
}

function renderSummary(summary) {
  const lines = [];
  lines.push("ztop · stop-audit 摘要");
  lines.push(`样本事件: ${summary.total} · 最新事件: ${formatAge(summary.latestTs)}`);
  lines.push(`全局 stopClass Top: ${summarizeTop(summary.byStopClass, 6)}`);
  lines.push("");
  lines.push("各代理:");
  const agents = [...summary.byAgent.entries()].sort((a, b) => b[1].latestTs - a[1].latestTs);
  for (const [agentId, item] of agents) {
    lines.push(`- ${agentId}: total=${item.total}, anomaly=${item.anomalies}, latest=${formatAge(item.latestTs)}, top=${summarizeTop(item.stopClasses, 3)}`);
  }
  lines.push("");
  lines.push("最近异常:");
  if (summary.anomalies.length === 0) {
    lines.push("- none");
  } else {
    for (const item of summary.anomalies.slice(0, DEFAULT_RECENT_ANOMALIES)) {
      const extras = [item.kind, item.accountId, item.error].filter(Boolean).join(" | ");
      lines.push(`- ${formatAge(item.ts)} · ${item.agentId} · ${item.stopClass}${extras ? ` · ${extras}` : ""}`);
    }
  }
  return lines.join("\n");
}

export function registerZtopCommand(api) {
  api.registerCommand({
    name: "ztop",
    description: "查看最近 stop-audit 摘要（六代理共享）",
    acceptsArgs: false,
    requireAuth: true,
    handler: async () => {
      try {
        const stateDir = api.runtime.state.resolveStateDir(process.env);
        const filePath = path.join(stateDir, "stop-audit", "events.jsonl");
        const records = await readTailJsonl(filePath);
        if (records.length === 0) {
          return { text: "ztop · 目前还没有 stop-audit 事件。" };
        }
        const summary = buildSummary(records);
        return { text: renderSummary(summary) };
      } catch (error) {
        return { text: `ztop 暂时不可用：${error instanceof Error ? error.message : String(error)}`, isError: true };
      }
    },
  });
}
