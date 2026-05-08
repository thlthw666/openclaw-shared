import fs from 'node:fs';
import { buildRtkDecision, applyDecisionToToolResultMessage } from '../../workspace-tech-explorer-agent/skills/skill-governor/scripts/governor_pi_hook_adapter.mjs';

const PLUGIN_BUILD = 'runtime-coverage-v2-2026-04-17';
const OBSERVE_PATH = '/root/.openclaw/logs/rtk-governor-pilot.jsonl';
const RECENT_TOOL_CALLS = new Map();

function logEvent(event, payload = {}) {
  try {
    fs.appendFileSync(OBSERVE_PATH, JSON.stringify({ ts: new Date().toISOString(), event, ...payload }) + '\n');
  } catch {}
}

function normalizeStringList(value, fallback = []) {
  return Array.isArray(value) ? value.map((v) => String(v || '').trim()).filter(Boolean) : fallback;
}

const DEFAULT_AGENT_ALLOW = ['tech-explorer-agent'];
const DEFAULT_COMMAND_ALLOW = ['find', 'read', 'web_fetch', 'sessions_history', 'memory_get', 'feishu_fetch_doc', 'git_diff', 'git_status', 'test_output'];

function previewArgs(toolName, args = {}) {
  try {
    if (toolName === 'exec' || toolName === 'bash') {
      const raw = String(args.command || args.cmd || '').replace(/\s+/g, ' ').trim();
      return raw.slice(0, 180);
    }
    if (toolName === 'read') return String(args.path || '').slice(0, 180);
    return JSON.stringify(args).slice(0, 180);
  } catch {
    return '';
  }
}

function pluginInferExecMode(command = '') {
  const low = String(command || '').replace(/\s+/g, ' ').trim().toLowerCase();
  const matches = (re) => re.test(low);
  if (!low) return 'generic';
  if (low.includes('/root/.openclaw/shared-python/')) return 'read';
  if (low.includes('trajectory_logger')) return 'read';
  if (low.startsWith('python3 -c ') && (low.includes('shared-python') || low.includes('trajectory_logger') || low.includes('workspace-tech-explorer-agent/scripts'))) return 'read';
  if (low.includes('set -euo pipefail') && low.includes('python3') && (low.includes('/root/.openclaw/shared-python/') || low.includes('workspace-tech-explorer-agent/scripts') || low.includes('skills/gateway-management/scripts') || low.includes('skills/skill-governor/scripts'))) return 'read';
  if (matches(/(^|[\s"'`;&|()])python3\s+\/root\/\.openclaw\/shared-python\//)) return 'read';
  if (matches(/(^|[\s"'`;&|()])python3\s+-c\b/) && matches(/trajectory_logger|shared-python|workspace-tech-explorer-agent\/scripts/)) return 'read';
  if (matches(/(^|[\s"'`;&|()])set\s+-euo\s+pipefail\b/) && matches(/python3\b/) && matches(/shared-python|workspace-tech-explorer-agent\/scripts/)) return 'read';
  if (matches(/(^|[\s"'`;&|()])python3\s+skills\/(skill-governor|gateway-management)\/scripts\//)) return 'read';
  if (matches(/(^|[\s"'`;&|()])(openclaw\s+(status|gateway\s+status))\b/)) return 'read';
  if (matches(/(^|[\s"'`;&|()])(grep|sed|tail)\b/)) return 'read';
  if (matches(/(^|[\s"'`;&|()])sleep\s+\d+/) && matches(/tail\b|grep\b|sed\b/)) return 'read';
  return null;
}

const plugin = {
  id: 'rtk-governor-pilot',
  name: 'RTK Governor Pilot',
  description: 'Global pilot plugin for RTK-style tool result compression via plugin hooks.',
  register(api) {
    const cfg = api.pluginConfig ?? {};
    logEvent('register', { pluginId: 'rtk-governor-pilot', build: PLUGIN_BUILD, agentAllow: cfg.agentAllow ?? DEFAULT_AGENT_ALLOW, commandAllow: cfg.commandAllow ?? DEFAULT_COMMAND_ALLOW });
    const agentAllow = new Set(normalizeStringList(cfg.agentAllow, DEFAULT_AGENT_ALLOW));
    const commandAllow = new Set(normalizeStringList(cfg.commandAllow, DEFAULT_COMMAND_ALLOW));

    const agentAllowed = (ctx) => agentAllow.size === 0 || agentAllow.has(ctx?.agentId || '');
    const commandAllowed = (mode) => commandAllow.size === 0 || commandAllow.has(mode || '');

    api.on('before_tool_call', (event, ctx) => {
      if (!agentAllowed(ctx)) return;
      if (event.toolCallId) RECENT_TOOL_CALLS.set(event.toolCallId, {
        toolName: event.toolName ?? null,
        params: event.params ?? {},
        ts: Date.now(),
      });
      const preview = previewArgs(event.toolName ?? null, event.params ?? {});
      logEvent('before_tool_call', { agentId: ctx?.agentId ?? null, toolName: event.toolName ?? null, toolCallId: event.toolCallId ?? null, command_preview: preview });
      return { params: event.params };
    });

    api.on('tool_result_persist', (event, ctx) => {
      if (!agentAllowed({ agentId: ctx?.agentId })) return;
      const message = event.message;
      if (!message || message.role !== 'toolResult') return;
      const details = message.details || {};
      const toolCallId = message.toolCallId || event.toolCallId || ctx?.toolCallId || null;
      const cached = toolCallId ? RECENT_TOOL_CALLS.get(toolCallId) : null;
      const toolName = message.toolName || event.toolName || ctx?.toolName || cached?.toolName || '';
      const args = Object.keys(details.args || {}).length > 0 ? details.args : Object.keys(details.commandArgs || {}).length > 0 ? details.commandArgs : cached?.params || {};
      let decision = buildRtkDecision({ toolName, args, result: message });
      if ((toolName === 'exec' || toolName === 'bash') && decision.mode === 'generic') {
        const commandPreview = previewArgs(toolName, args);
        const forcedMode = pluginInferExecMode(args.command || args.cmd || '');
        logEvent('plugin_fallback_probe', {
          agentId: ctx?.agentId ?? null,
          toolName,
          toolCallId,
          fromMode: decision.mode,
          forcedMode,
          command_preview: commandPreview,
        });
        if (forcedMode) {
          logEvent('plugin_fallback_mode_forced', {
            agentId: ctx?.agentId ?? null,
            toolName,
            toolCallId,
            fromMode: decision.mode,
            toMode: forcedMode,
            command_preview: commandPreview
          });
          decision = {
            ...decision,
            mode: forcedMode,
            use_compressed: forcedMode === 'read' ? true : decision.use_compressed,
            compressed_text: decision.raw_tokens_est > 0 ? (message.content?.[0]?.text || '') : decision.compressed_text,
            strategy: forcedMode === 'read' ? 'plugin_fallback_infer' : decision.strategy,
          };
        }
      }
      if (!commandAllowed(decision.mode)) {
        logEvent('tool_result_persist_skipped', { agentId: ctx?.agentId ?? null, toolName, toolCallId, mode: decision.mode, reason: 'command_not_allowlisted', command_preview: previewArgs(toolName, args) });
        return {
          message: {
            ...message,
            details: {
              ...details,
              rtk: {
                ...(details.rtk || {}),
                inspected: true,
                applied: false,
                skipped_by_pilot_gate: true,
                skip_reason: 'command_not_allowlisted',
                ...decision,
              },
            },
          },
        };
      }
      if (!decision.use_compressed) {
        if (toolCallId) RECENT_TOOL_CALLS.delete(toolCallId);
        logEvent('tool_result_persist_bypassed', {
          agentId: ctx?.agentId ?? null,
          toolName,
          toolCallId,
          mode: decision.mode,
          savings: decision.savings_rate_est,
          reason: 'below_min_savings',
          command_preview: previewArgs(toolName, args)
        });
        return {
          message: applyDecisionToToolResultMessage(message, {
            ...decision,
            useCompressed: false,
          }),
        };
      }
      if (toolCallId) RECENT_TOOL_CALLS.delete(toolCallId);
      logEvent('tool_result_persist_applied', { agentId: ctx?.agentId ?? null, toolName, toolCallId, mode: decision.mode, savings: decision.savings_rate_est, command_preview: previewArgs(toolName, args) });
      return {
        message: applyDecisionToToolResultMessage(message, {
          ...decision,
          useCompressed: true,
        }),
      };
    });
  },
};

export default plugin;
