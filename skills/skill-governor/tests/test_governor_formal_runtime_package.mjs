#!/usr/bin/env node
import assert from 'node:assert/strict';
import { createLoopConfigPatch } from '../scripts/governor_pi_runtime_bindings.mjs';

async function main() {
  const original = {
    OPENCLAW_GOVERNOR_RTK_PILOT: process.env.OPENCLAW_GOVERNOR_RTK_PILOT,
    OPENCLAW_GOVERNOR_RTK_AGENT_ALLOW: process.env.OPENCLAW_GOVERNOR_RTK_AGENT_ALLOW,
    OPENCLAW_GOVERNOR_RTK_COMMANDS: process.env.OPENCLAW_GOVERNOR_RTK_COMMANDS,
  };
  try {
    const runtimeCtx = { agentId: 'tech-explorer-agent', sessionKey: 'agent:tech-explorer-agent:main' };
    process.env.OPENCLAW_GOVERNOR_RTK_PILOT = '1';
    process.env.OPENCLAW_GOVERNOR_RTK_AGENT_ALLOW = 'tech-explorer-agent';
    process.env.OPENCLAW_GOVERNOR_RTK_COMMANDS = 'read,find,web_fetch,sessions_history,memory_get,feishu_fetch_doc,git_diff,git_status,test_output';

    const patch = createLoopConfigPatch(runtimeCtx);
    assert.equal(patch.attachToAgentRunner, true);
    assert.equal(typeof patch.patchFields.transformContext, 'function');
    assert.equal(typeof patch.patchFields.beforeToolCall, 'function');
    assert.equal(typeof patch.patchFields.afterToolCall, 'function');

    console.log(JSON.stringify({
      ok: true,
      attachToAgentRunner: patch.attachToAgentRunner,
      patchKeys: Object.keys(patch.patchFields),
      note: 'Formal runtime package shape verified: patchFields ready for transformContext/beforeToolCall/afterToolCall.'
    }, null, 2));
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
