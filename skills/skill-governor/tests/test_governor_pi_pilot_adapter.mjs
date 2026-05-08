#!/usr/bin/env node
import assert from 'node:assert/strict';
import { createPilotHooks, createPilotManifest } from '../scripts/governor_pi_pilot_adapter.mjs';

function buildToolResult(toolName, text, command) {
  return {
    role: 'toolResult',
    toolCallId: 'tc_1',
    toolName,
    content: [{ type: 'text', text }],
    details: { args: { command } },
    isError: false,
    timestamp: Date.now(),
  };
}

async function main() {
  const original = {
    OPENCLAW_GOVERNOR_RTK_PILOT: process.env.OPENCLAW_GOVERNOR_RTK_PILOT,
    OPENCLAW_GOVERNOR_RTK_AGENT_ALLOW: process.env.OPENCLAW_GOVERNOR_RTK_AGENT_ALLOW,
    OPENCLAW_GOVERNOR_RTK_SESSION_ALLOW: process.env.OPENCLAW_GOVERNOR_RTK_SESSION_ALLOW,
    OPENCLAW_GOVERNOR_RTK_COMMANDS: process.env.OPENCLAW_GOVERNOR_RTK_COMMANDS,
  };
  try {
    const runtimeCtx = { agentId: 'tech-explorer-agent', sessionKey: 'agent:tech-explorer-agent:main' };

    delete process.env.OPENCLAW_GOVERNOR_RTK_PILOT;
    let hooks = createPilotHooks(runtimeCtx);
    let out = await hooks.transformContext([buildToolResult('read', Array.from({ length: 160 }, (_, i) => `line ${i}`).join('\n'), 'read /tmp/demo')]);
    assert.equal(out[0].content[0].text.includes('omitted'), false);

    process.env.OPENCLAW_GOVERNOR_RTK_PILOT = '1';
    process.env.OPENCLAW_GOVERNOR_RTK_AGENT_ALLOW = 'tech-explorer-agent';
    process.env.OPENCLAW_GOVERNOR_RTK_COMMANDS = 'read,find,web_fetch,sessions_history,memory_get,feishu_fetch_doc,git_diff,git_status,test_output';
    hooks = createPilotHooks(runtimeCtx);

    out = await hooks.transformContext([buildToolResult('read', Array.from({ length: 160 }, (_, i) => `line ${i}`).join('\n'), 'read /tmp/demo')]);
    assert.match(out[0].content[0].text, /omitted/);
    assert.equal(out[0].details.rtk.applied, true);

    const bigDiff = [
      'diff --git a/a b/a',
      'index 1..2 100644',
      ...Array.from({ length: 140 }, (_, i) => `@@ -${i + 1},1 +${i + 1},1 @@`),
      ...Array.from({ length: 140 }, (_, i) => `-old line ${i}`),
      ...Array.from({ length: 140 }, (_, i) => `+new line ${i}`),
    ].join('\n');
    out = await hooks.transformContext([buildToolResult('exec', bigDiff, 'cd /repo && git diff --cached')]);
    assert.equal(out[0].details.rtk.applied, true);
    assert.equal(out[0].details.rtk.mode, 'git_diff');

    const noisyTestOutput = [
      ...Array.from({ length: 160 }, (_, i) => `noise line ${i}`),
      'collected 2 items',
      'test_x failed',
      'AssertionError: boom',
      '1 passed, 1 failed',
    ].join('\n');
    out = await hooks.transformContext([buildToolResult('exec', noisyTestOutput, 'pnpm test -- --runInBand')]);
    assert.equal(out[0].details.rtk.applied, true);
    assert.equal(out[0].details.rtk.mode, 'test_output');

    process.env.OPENCLAW_GOVERNOR_RTK_COMMANDS = 'read,find,web_fetch';
    hooks = createPilotHooks(runtimeCtx);
    out = await hooks.transformContext([buildToolResult('sessions_history', ['user: hi', ...Array.from({ length: 20 }, (_, i) => `assistant: msg ${i}`)].join('\n'), 'sessions_history current')]);
    assert.equal(out[0].details.rtk.applied, false);
    assert.equal(out[0].details.rtk.skipped_by_pilot_gate, true);
    assert.equal(out[0].details.rtk.skip_reason, 'command_not_allowlisted');

    process.env.OPENCLAW_GOVERNOR_RTK_COMMANDS = 'read,find,web_fetch,sessions_history,memory_get,feishu_fetch_doc,git_diff,git_status,test_output';
    const manifest = createPilotManifest(runtimeCtx);
    assert.equal(manifest.enabled, true);

    console.log(JSON.stringify({ ok: true, manifest, allowlistedReadApplied: true, gitDiffApplied: true, testOutputApplied: true, sessionsHistorySkipped: true }, null, 2));
  } finally {
    for (const [k, v] of Object.entries(original)) {
      if (v == null) delete process.env[k];
      else process.env[k] = v;
    }
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
