#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';

const root = '/root/.openclaw/workspace-tech-explorer-agent/.openclaw/extensions/rtk-governor-pilot';
const manifestPath = path.join(root, 'openclaw.plugin.json');
const entryPath = path.join(root, 'index.mjs');

function main() {
  const result = {
    root,
    manifestExists: fs.existsSync(manifestPath),
    entryExists: fs.existsSync(entryPath),
    pluginId: null,
    enabledByDefault: null,
    importsGovernorHookAdapter: false,
    status: 'unknown',
  };

  if (result.manifestExists) {
    const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
    result.pluginId = manifest.id || null;
    result.enabledByDefault = manifest.enabledByDefault === true;
  }
  if (result.entryExists) {
    const source = fs.readFileSync(entryPath, 'utf8');
    result.importsGovernorHookAdapter = source.includes('governor_pi_hook_adapter');
  }

  result.status = result.manifestExists && result.entryExists && result.importsGovernorHookAdapter ? 'ready' : 'incomplete';
  console.log(JSON.stringify(result, null, 2));
}

main();
