#!/usr/bin/env node
import assert from 'node:assert/strict';
import { createRuntimePilotBindings, createLoopConfigPatch, shouldAttachToAgentRunner } from '../scripts/governor_pi_runtime_bindings.mjs';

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
    let bindings = createRuntimePilotBindings(runtimeCtx);
    assert.equal(bindings.attachToAgentRunner, false);
    assert.equal(shouldAttachToAgentRunner(runtimeCtx), false);
    assert.deepEqual(Object.keys(createLoopConfigPatch(runtimeCtx).patchFields), []);

    process.env.OPENCLAW_GOVERNOR_RTK_PILOT = '1';
    process.env.OPENCLAW_GOVERNOR_RTK_AGENT_ALLOW = 'tech-explorer-agent';
    process.env.OPENCLAW_GOVERNOR_RTK_COMMANDS = 'read,find,web_fetch';

    bindings = createRuntimePilotBindings(runtimeCtx);
    assert.equal(bindings.attachToAgentRunner, true);
    assert.equal(typeof bindings.hooks.transformContext, 'function');
    assert.equal(typeof bindings.hooks.beforeToolCall, 'function');
    assert.equal(typeof bindings.hooks.afterToolCall, 'function');

    const patch = createLoopConfigPatch(runtimeCtx);
    assert.equal(patch.attachToAgentRunner, true);
    assert.equal(typeof patch.patchFields.transformContext, 'function');
    assert.equal(typeof patch.patchFields.beforeToolCall, 'function');
    assert.equal(typeof patch.patchFields.afterToolCall, 'function');

    console.log(JSON.stringify({ ok: true, manifest: bindings.manifest, patchKeys: Object.keys(patch.patchFields) }, null, 2));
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
