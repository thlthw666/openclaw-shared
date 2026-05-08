const FLAG_ENABLE = 'OPENCLAW_GOVERNOR_RTK_PILOT';
const FLAG_AGENT = 'OPENCLAW_GOVERNOR_RTK_AGENT_ALLOW';
const FLAG_SESSION = 'OPENCLAW_GOVERNOR_RTK_SESSION_ALLOW';
const FLAG_COMMANDS = 'OPENCLAW_GOVERNOR_RTK_COMMANDS';

import {
  inferExecMode,
  buildRtkDecision,
  applyDecisionToToolResultMessage,
  applyDecisionToToolResultPayload,
} from './governor_pi_hook_adapter.mjs';

function parseListEnv(name) {
  return String(process.env[name] || '')
    .split(',')
    .map((v) => v.trim())
    .filter(Boolean);
}

function isEnabled() {
  return String(process.env[FLAG_ENABLE] || '') === '1';
}

function agentAllowed(runtimeCtx = {}) {
  const allow = parseListEnv(FLAG_AGENT);
  if (allow.length === 0) return true;
  return allow.includes(runtimeCtx.agentId || '');
}

function sessionAllowed(runtimeCtx = {}) {
  const allow = parseListEnv(FLAG_SESSION);
  if (allow.length === 0) return true;
  return allow.includes(runtimeCtx.sessionKey || '');
}

function commandAllowed(mode) {
  const allow = parseListEnv(FLAG_COMMANDS);
  if (allow.length === 0) return true;
  return allow.includes(mode);
}

function pilotEnabled(runtimeCtx = {}) {
  return isEnabled() && agentAllowed(runtimeCtx) && sessionAllowed(runtimeCtx);
}

function skippedDecision(baseDecision, reason) {
  return {
    ...baseDecision,
    useCompressed: false,
    skipped_by_pilot_gate: true,
    skip_reason: reason,
  };
}

export function createPilotHooks(runtimeCtx = {}) {
  return {
    transformContext: async (messages, signal) => {
      if (signal?.aborted) return messages;
      if (!pilotEnabled(runtimeCtx)) return messages;
      try {
        return messages.map((message) => {
          if (!message || message.role !== 'toolResult') return message;
          const details = message.details || {};
          const toolName = message.toolName || details.toolName || '';
          const args = details.args || details.commandArgs || {};
          const decision = buildRtkDecision({ toolName, args, result: message });
          if (!commandAllowed(decision.mode)) {
            return applyDecisionToToolResultMessage(message, skippedDecision(decision, 'command_not_allowlisted'));
          }
          return applyDecisionToToolResultMessage(message, {
            ...decision,
            useCompressed: decision.use_compressed,
          });
        });
      } catch {
        return messages;
      }
    },
    beforeToolCall: async (_context, signal) => {
      if (signal?.aborted) return undefined;
      if (!pilotEnabled(runtimeCtx)) return undefined;
      return undefined;
    },
    afterToolCall: async (context, signal) => {
      if (signal?.aborted) return undefined;
      if (!pilotEnabled(runtimeCtx)) return undefined;
      try {
        const decision = buildRtkDecision({ toolName: context.toolCall?.name || '', args: context.args || {}, result: context.result });
        if (!commandAllowed(decision.mode)) {
          return applyDecisionToToolResultPayload(context.result, skippedDecision(decision, 'command_not_allowlisted'));
        }
        return applyDecisionToToolResultPayload(context.result, {
          ...decision,
          useCompressed: decision.use_compressed,
        });
      } catch {
        return undefined;
      }
    },
  };
}

export function createPilotManifest(runtimeCtx = {}) {
  return {
    enabled: pilotEnabled(runtimeCtx),
    runtimeCtx,
    flags: {
      [FLAG_ENABLE]: process.env[FLAG_ENABLE] || '',
      [FLAG_AGENT]: process.env[FLAG_AGENT] || '',
      [FLAG_SESSION]: process.env[FLAG_SESSION] || '',
      [FLAG_COMMANDS]: process.env[FLAG_COMMANDS] || '',
    },
  };
}
