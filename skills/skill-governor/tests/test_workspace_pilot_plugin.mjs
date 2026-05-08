#!/usr/bin/env node
import assert from 'node:assert/strict';
import plugin from '../../../.openclaw/extensions/rtk-governor-pilot/index.mjs';

function createApi(pluginConfig = {}) {
  const handlers = new Map();
  return {
    pluginConfig,
    on(name, handler) {
      handlers.set(name, handler);
    },
    handlers,
  };
}

function toolResult(toolName, text, command, toolCallId = 'tc_1') {
  return {
    role: 'toolResult',
    toolCallId,
    toolName,
    content: [{ type: 'text', text }],
    details: command ? { args: { command } } : { args: {} },
    timestamp: Date.now(),
  };
}

async function main() {
  const api = createApi({ agentAllow: ['tech-explorer-agent'], commandAllow: ['find', 'read', 'web_fetch'] });
  plugin.register(api);

  assert.equal(typeof api.handlers.get('before_tool_call'), 'function');
  assert.equal(typeof api.handlers.get('tool_result_persist'), 'function');

  const before = api.handlers.get('before_tool_call')({ toolName: 'read', toolCallId: 'tc_read', params: { command: 'read /tmp/demo' } }, { agentId: 'tech-explorer-agent' });
  assert.deepEqual(before, { params: { command: 'read /tmp/demo' } });

  const readResult = api.handlers.get('tool_result_persist')({
    toolName: 'read',
    toolCallId: 'tc_read',
    message: toolResult('read', Array.from({ length: 160 }, (_, i) => `line ${i}`).join('\n'), 'read /tmp/demo', 'tc_read'),
  }, { agentId: 'tech-explorer-agent', toolName: 'read', toolCallId: 'tc_read' });
  assert.ok(readResult.message.details.rtk.applied);
  assert.match(readResult.message.content[0].text, /omitted/);

  api.handlers.get('before_tool_call')({ toolName: 'exec', toolCallId: 'tc_find', params: { command: 'find /tmp -maxdepth 2 -type f' } }, { agentId: 'tech-explorer-agent' });
  const execAllowed = api.handlers.get('tool_result_persist')({
    toolName: 'exec',
    toolCallId: 'tc_find',
    message: toolResult('exec', Array.from({ length: 120 }, (_, i) => `/tmp/dir${i % 5}/file-${i}.txt`).join('\n'), '', 'tc_find'),
  }, { agentId: 'tech-explorer-agent', toolName: 'exec', toolCallId: 'tc_find' });
  assert.equal(execAllowed.message.details.rtk.applied, true);

  api.handlers.get('before_tool_call')({ toolName: 'sessions_history', toolCallId: 'tc_hist', params: { command: 'sessions_history current' } }, { agentId: 'tech-explorer-agent' });
  const skipped = api.handlers.get('tool_result_persist')({
    toolName: 'sessions_history',
    toolCallId: 'tc_hist',
    message: toolResult('sessions_history', ['user: hi', ...Array.from({ length: 20 }, (_, i) => `assistant: msg ${i}`)].join('\n'), 'sessions_history current', 'tc_hist'),
  }, { agentId: 'tech-explorer-agent', toolName: 'sessions_history', toolCallId: 'tc_hist' });
  assert.equal(skipped.message.details.rtk.applied, false);
  assert.equal(skipped.message.details.rtk.skipped_by_pilot_gate, true);
  assert.equal(skipped.message.details.rtk.skip_reason, 'command_not_allowlisted');

  console.log(JSON.stringify({ ok: true, hooks: Array.from(api.handlers.keys()) }, null, 2));
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
