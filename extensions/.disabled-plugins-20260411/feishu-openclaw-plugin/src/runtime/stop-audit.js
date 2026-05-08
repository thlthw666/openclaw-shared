import fs from "node:fs/promises";
import path from "node:path";

let stopAuditDir = null;
let appendChain = Promise.resolve();
let listenersRegistered = false;
let deliveryWatchTimer = null;
const recentAgentEndsByChannel = new Map();
const pendingDeliveries = new Map();
const RECENT_AGENT_END_TTL_MS = 15_000;
const PENDING_DELIVERY_TTL_MS = 20_000;
const DELIVERY_WATCH_INTERVAL_MS = 5_000;

function nowIso() {
  return new Date().toISOString();
}

async function ensureAuditDir() {
  if (!stopAuditDir) return null;
  await fs.mkdir(stopAuditDir, { recursive: true });
  return stopAuditDir;
}

function trimRecentAgentEnds() {
  const cutoff = Date.now() - RECENT_AGENT_END_TTL_MS;
  for (const [channelId, items] of recentAgentEndsByChannel.entries()) {
    const next = items.filter((item) => item.ts >= cutoff);
    if (next.length > 0) recentAgentEndsByChannel.set(channelId, next);
    else recentAgentEndsByChannel.delete(channelId);
  }
}

function rememberRecentAgentEnd(entry) {
  const key = entry.channelId || "unknown";
  const list = recentAgentEndsByChannel.get(key) || [];
  list.push(entry);
  recentAgentEndsByChannel.set(key, list);
  trimRecentAgentEnds();
}

function findNearestRecentAgentEnd(channelId) {
  trimRecentAgentEnds();
  const list = recentAgentEndsByChannel.get(channelId || "unknown") || [];
  if (list.length === 0) return null;
  return list[list.length - 1] || null;
}

function classifyLifecycleEnd(data) {
  const stopReason = typeof data?.stopReason === "string" ? data.stopReason : undefined;
  const aborted = data?.aborted === true;
  if (aborted) return "aborted_stop";
  if (!stopReason) return "unknown_stop";
  if (["error", "exception", "failed"].includes(stopReason)) return "run_error_stop";
  if (["end_turn", "stop", "complete", "completed"].includes(stopReason)) return "stable_stop";
  if (["max_tokens", "length"].includes(stopReason)) return "token_limit_stop";
  return `stop_reason:${stopReason}`;
}

function appendEvent(record) {
  appendChain = appendChain
    .then(async () => {
      const dir = await ensureAuditDir();
      if (!dir) return;
      const file = path.join(dir, "events.jsonl");
      await fs.appendFile(file, `${JSON.stringify(record)}\n`, "utf8");
    })
    .catch(() => {});
  return appendChain;
}

function resolveBoundFeishuAccounts(config, agentId) {
  const accounts = new Set();
  const bindings = Array.isArray(config?.bindings) ? config.bindings : [];
  for (const binding of bindings) {
    if (!binding || binding.agentId !== agentId) continue;
    if (binding.match?.channel !== "feishu") continue;
    if (typeof binding.match?.accountId === "string" && binding.match.accountId.trim()) {
      accounts.add(binding.match.accountId.trim());
    }
  }
  const configuredAccounts = config?.channels?.feishu?.accounts;
  if (configuredAccounts && typeof configuredAccounts === "object" && agentId && configuredAccounts[agentId]) {
    accounts.add(agentId);
  }
  return [...accounts];
}

function shouldExpectDelivery(event, ctx) {
  if (!ctx?.agentId) return false;
  if (ctx?.channelId !== "feishu") return false;
  if (ctx?.trigger !== "user") return false;
  if (event?.success !== true) return false;
  return true;
}

function trackExpectedDelivery(config, record) {
  const expectedAccountIds = resolveBoundFeishuAccounts(config, record.agentId);
  pendingDeliveries.set(record.sessionKey, {
    ...record,
    expectedAccountIds,
    cleared: false,
  });
}

function clearPendingDelivery(sessionKey) {
  pendingDeliveries.delete(sessionKey);
}

function matchPendingDeliveryByMessage(ctx) {
  const channelId = ctx?.channelId || "unknown";
  const accountId = typeof ctx?.accountId === "string" ? ctx.accountId : undefined;
  const now = Date.now();
  const matches = [];
  for (const pending of pendingDeliveries.values()) {
    if (pending.channelId !== channelId) continue;
    if (now - pending.ts > PENDING_DELIVERY_TTL_MS + RECENT_AGENT_END_TTL_MS) continue;
    if (accountId && pending.expectedAccountIds.length > 0 && !pending.expectedAccountIds.includes(accountId)) continue;
    matches.push(pending);
  }
  if (matches.length === 0) return null;
  matches.sort((a, b) => a.ts - b.ts);
  return matches[0];
}

function classifyMessageSent(event, ctx) {
  const linkedPending = matchPendingDeliveryByMessage(ctx);
  if (linkedPending) clearPendingDelivery(linkedPending.sessionKey);
  if (event?.success === true) {
    return {
      stopClass: "delivery_ok",
      linkedSessionKey: linkedPending?.sessionKey,
      linkedAgentId: linkedPending?.agentId,
      linkedRunEndedAt: linkedPending?.at,
    };
  }
  if (linkedPending) {
    return {
      stopClass: "delivery_tail_stop",
      linkedSessionKey: linkedPending.sessionKey,
      linkedAgentId: linkedPending.agentId,
      linkedRunEndedAt: linkedPending.at,
    };
  }
  const nearest = findNearestRecentAgentEnd(ctx?.channelId);
  const likelyTailStop = Boolean(nearest && Date.now() - nearest.ts <= RECENT_AGENT_END_TTL_MS);
  return {
    stopClass: likelyTailStop ? "delivery_tail_stop" : "delivery_failed_unlinked",
    linkedSessionKey: nearest?.sessionKey,
    linkedAgentId: nearest?.agentId,
    linkedRunEndedAt: nearest?.at,
  };
}

function sweepPendingDeliveries() {
  const now = Date.now();
  for (const [sessionKey, pending] of pendingDeliveries.entries()) {
    if (now - pending.ts < PENDING_DELIVERY_TTL_MS) continue;
    pendingDeliveries.delete(sessionKey);
    appendEvent({
      source: "watchdog",
      kind: "delivery_missing_after_agent_end",
      at: nowIso(),
      ts: now,
      sessionKey: pending.sessionKey,
      agentId: pending.agentId,
      channelId: pending.channelId,
      trigger: pending.trigger,
      expectedAccountIds: pending.expectedAccountIds,
      stopClass: "delivery_missing_after_agent_end",
      linkedRunEndedAt: pending.at,
    });
  }
}

function startDeliveryWatchdog() {
  if (deliveryWatchTimer) return;
  deliveryWatchTimer = setInterval(() => {
    try {
      sweepPendingDeliveries();
    } catch {}
  }, DELIVERY_WATCH_INTERVAL_MS);
  deliveryWatchTimer.unref?.();
}

export function registerStopAudit(api) {
  api.registerService({
    id: "feishu-stop-audit",
    async start(ctx) {
      stopAuditDir = path.join(ctx.stateDir, "stop-audit");
      await ensureAuditDir();
      startDeliveryWatchdog();
      if (listenersRegistered) return;
      listenersRegistered = true;
      api.runtime.events.onAgentEvent((evt) => {
        try {
          const data = evt?.data || {};
          if (evt?.stream === "lifecycle" && data?.phase === "end") {
            appendEvent({
              source: "agent_event",
              kind: "lifecycle_end",
              at: nowIso(),
              ts: Date.now(),
              runId: evt.runId,
              sessionKey: evt.sessionKey,
              seq: evt.seq,
              stopReason: typeof data.stopReason === "string" ? data.stopReason : undefined,
              aborted: data.aborted === true,
              stopClass: classifyLifecycleEnd(data),
              data,
            });
            return;
          }
          if (evt?.stream === "error") {
            appendEvent({
              source: "agent_event",
              kind: "error_stream",
              at: nowIso(),
              ts: Date.now(),
              runId: evt.runId,
              sessionKey: evt.sessionKey,
              seq: evt.seq,
              data,
              stopClass: "run_error_stream",
            });
          }
        } catch (error) {
          ctx.logger.warn(`stop-audit agent event listener failed: ${error}`);
        }
      });
      await appendEvent({
        source: "service",
        kind: "start",
        at: nowIso(),
        ts: Date.now(),
        pluginId: api.id,
        version: api.runtime.version,
      });
    },
    async stop() {
      if (deliveryWatchTimer) {
        clearInterval(deliveryWatchTimer);
        deliveryWatchTimer = null;
      }
    },
  });

  api.on("session_start", (event, ctx) => {
    return appendEvent({
      source: "hook",
      kind: "session_start",
      at: nowIso(),
      ts: Date.now(),
      sessionId: event.sessionId,
      sessionKey: event.sessionKey,
      resumedFrom: event.resumedFrom,
      agentId: ctx.agentId,
    });
  });

  api.on("session_end", (event, ctx) => {
    clearPendingDelivery(event.sessionKey);
    return appendEvent({
      source: "hook",
      kind: "session_end",
      at: nowIso(),
      ts: Date.now(),
      sessionId: event.sessionId,
      sessionKey: event.sessionKey,
      messageCount: event.messageCount,
      durationMs: event.durationMs,
      agentId: ctx.agentId,
    });
  });

  api.on("agent_end", (event, ctx) => {
    const record = {
      source: "hook",
      kind: "agent_end",
      at: nowIso(),
      ts: Date.now(),
      sessionKey: ctx.sessionKey,
      agentId: ctx.agentId,
      channelId: ctx.channelId,
      trigger: ctx.trigger,
      success: event.success === true,
      error: event.error,
      durationMs: event.durationMs,
      stopClass: event.success === true ? "agent_end_success" : event.error === "aborted" ? "agent_end_aborted" : "agent_end_error",
    };
    rememberRecentAgentEnd(record);
    if (shouldExpectDelivery(event, ctx)) {
      trackExpectedDelivery(api.config, record);
    } else {
      clearPendingDelivery(ctx.sessionKey);
    }
    return appendEvent(record);
  });

  api.on("message_sent", (event, ctx) => {
    const delivery = classifyMessageSent(event, ctx);
    return appendEvent({
      source: "hook",
      kind: "message_sent",
      at: nowIso(),
      ts: Date.now(),
      channelId: ctx.channelId,
      accountId: ctx.accountId,
      conversationId: ctx.conversationId,
      to: event.to,
      success: event.success === true,
      error: event.error,
      stopClass: delivery.stopClass,
      linkedSessionKey: delivery.linkedSessionKey,
      linkedAgentId: delivery.linkedAgentId,
      linkedRunEndedAt: delivery.linkedRunEndedAt,
    });
  });
}
