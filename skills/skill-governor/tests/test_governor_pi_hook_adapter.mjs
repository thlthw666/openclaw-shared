#!/usr/bin/env node
import assert from 'node:assert/strict';
import { inferExecMode, buildRtkDecision } from '../scripts/governor_pi_hook_adapter.mjs';

async function main() {
  assert.equal(inferExecMode('git diff --stat'), 'git_diff');
  assert.equal(inferExecMode('cd /repo && git diff --cached'), 'git_diff');
  assert.equal(inferExecMode("bash -lc 'git status --short'"), 'git_status');
  assert.equal(inferExecMode('pnpm test -- --runInBand'), 'test_output');
  assert.equal(inferExecMode('node skills/skill-governor/tests/test_governor_pi_hook_adapter.mjs'), 'test_output');
  assert.equal(inferExecMode('npm run test'), 'test_output');
  assert.equal(inferExecMode('cargo test -q'), 'test_output');

  assert.equal(inferExecMode('python3 skills/gateway-management/scripts/analyze_pilot_log.py --since 2026-04-17T09:27:03Z'), 'read');
  assert.equal(inferExecMode("python3 /root/.openclaw/shared-python/trajectory_logger.py heartbeat '{}' 'HEARTBEAT触发'"), 'read');
  assert.equal(inferExecMode("python3 -c \"import sys; sys.path.insert(0, '/root/.openclaw/shared-python'); from trajectory_logger import log; log('heartbeat', {}, 'HEARTBEAT触发', success=True)\""), 'read');
  assert.equal(inferExecMode("set -euo pipefail cd /root/.openclaw/workspace-tech-explorer-agent TS=$(date) OUT=$(python3 /root/.openclaw/workspace-tech-explorer-agent/scripts/foo.py)"), 'read');
  assert.equal(inferExecMode('openclaw status --deep'), 'read');
  assert.equal(inferExecMode("grep -RIn 'SIGUSR1' /usr/lib/node_modules/openclaw/dist"), 'read');
  assert.equal(inferExecMode("sleep 2; tail -n 30 /tmp/openclaw/openclaw-2026-04-17.log"), 'read');

  const gitStatus = buildRtkDecision({
    toolName: 'exec',
    args: { command: "bash -lc 'git status --short'" },
    result: {
      content: [{ type: 'text', text: ' M src/a.ts\n M src/b.ts\n?? tmp.txt\n' }],
      details: {},
    },
  });
  assert.equal(gitStatus.mode, 'git_status');

  const gitDiff = buildRtkDecision({
    toolName: 'exec',
    args: { command: 'cd /repo && git diff --cached' },
    result: {
      content: [{ type: 'text', text: ['diff --git a/a.ts b/a.ts', 'index 111..222 100644', '@@ -1,2 +1,2 @@', '-old', '+new'].join('\n') }],
      details: {},
    },
  });
  assert.equal(gitDiff.mode, 'git_diff');
  assert.match(gitDiff.compressed_text, /diff --git/);

  const testOut = buildRtkDecision({
    toolName: 'exec',
    args: { command: 'pnpm test -- --runInBand' },
    result: {
      content: [{ type: 'text', text: ['collected 10 items', 'test_a passed', 'test_b failed', 'AssertionError: boom'].join('\n') }],
      details: {},
    },
  });
  assert.equal(testOut.mode, 'test_output');
  assert.match(testOut.compressed_text, /failed|AssertionError|passed|collected/);

  const findShort = buildRtkDecision({
    toolName: 'exec',
    args: { command: 'find skills -maxdepth 1 -type f' },
    result: {
      content: [{ type: 'text', text: ['skills/a.js', 'skills/b.js', 'skills/c.js'].join('\n') }],
      details: {},
    },
  });
  assert.equal(findShort.mode, 'find');
  assert.equal(findShort.use_compressed, false);

  const analysisOut = buildRtkDecision({
    toolName: 'exec',
    args: { command: 'python3 skills/gateway-management/scripts/analyze_pilot_log.py --since 2026-04-17T09:27:03Z' },
    result: {
      content: [{ type: 'text', text: ['{', '  "applied": 40,', '  "bypassed": 38,', '  "skipped": 80', '}'].join('\n') }],
      details: {},
    },
  });
  assert.equal(analysisOut.mode, 'read');

  console.log(JSON.stringify({ ok: true, gitStatus: gitStatus.mode, gitDiff: gitDiff.mode, testOut: testOut.mode, findShortCompressed: findShort.use_compressed, analysisMode: analysisOut.mode }, null, 2));
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
