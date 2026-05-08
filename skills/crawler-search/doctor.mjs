#!/usr/bin/env node

import { execSync } from 'node:child_process';

function checkCmd(cmd) {
  try {
    const out = execSync(`${cmd} --version`, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
    return { ok: true, detail: out.trim().split('\n')[0] };
  } catch {
    return { ok: false, detail: 'not found' };
  }
}

function main() {
  const checks = {
    node: checkCmd('node'),
    ytDlp: checkCmd('yt-dlp'),
    gh: checkCmd('gh'),
    exaKey: { ok: Boolean(process.env.EXA_API_KEY), detail: process.env.EXA_API_KEY ? 'configured' : 'missing' }
  };

  const summary = {
    ok: checks.node.ok,
    checks
  };

  process.stdout.write(JSON.stringify(summary, null, 2));
}

main();
