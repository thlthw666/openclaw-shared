#!/usr/bin/env node

import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

function usageAndExit(msg, code = 1) {
  if (msg) console.error('[crawler-pipeline]', msg);
  console.error(
    'Usage: node run_pipeline.mjs --question "..." --queries "[...]" ' +
      '[--engine auto] [--mode quick|standard|deep] [--max-results 6] [--max-learnings 16] [--prefer-exa true|false] [--prefer-grok true|false] [--out-prefix /tmp/crawler_run]'
  );
  process.exit(code);
}

function parseBool(v, dft = false) {
  if (v == null) return dft;
  const s = String(v).toLowerCase();
  if (['1', 'true', 'yes', 'y'].includes(s)) return true;
  if (['0', 'false', 'no', 'n'].includes(s)) return false;
  return dft;
}

function parseArgs(argv) {
  const args = {
    question: '',
    queries: '',
    engine: 'auto',
    mode: 'standard',
    maxResults: 6,
    maxLearnings: 16,
    preferExa: false,
    preferGrok: false,
    outPrefix: ''
  };

  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];
    if (k === '--question') {
      args.question = v;
      i++;
    } else if (k === '--queries') {
      args.queries = v;
      i++;
    } else if (k === '--engine') {
      args.engine = v;
      i++;
    } else if (k === '--mode') {
      args.mode = v;
      i++;
    } else if (k === '--max-results') {
      args.maxResults = Number.parseInt(v, 10);
      i++;
    } else if (k === '--max-learnings') {
      args.maxLearnings = Number.parseInt(v, 10);
      i++;
    } else if (k === '--prefer-exa') {
      args.preferExa = parseBool(v, false);
      i++;
    } else if (k === '--prefer-grok') {
      args.preferGrok = parseBool(v, false);
      i++;
    } else if (k === '--out-prefix') {
      args.outPrefix = v;
      i++;
    } else if (k === '--help' || k === '-h') {
      usageAndExit('', 0);
    } else {
      usageAndExit(`Unknown arg: ${k}`);
    }
  }

  if (!args.question) usageAndExit('ERROR: --question is required');
  if (!args.queries) usageAndExit('ERROR: --queries is required');
  if (!['quick', 'standard', 'deep'].includes(args.mode)) usageAndExit('ERROR: --mode must be quick|standard|deep');
  if (!Number.isFinite(args.maxResults) || args.maxResults <= 0) usageAndExit('ERROR: --max-results must be positive');
  if (!Number.isFinite(args.maxLearnings) || args.maxLearnings <= 0) usageAndExit('ERROR: --max-learnings must be positive');

  try {
    const parsed = JSON.parse(args.queries);
    if (!Array.isArray(parsed) || parsed.length === 0) throw new Error('queries must be non-empty array');
  } catch (e) {
    usageAndExit(`ERROR: --queries invalid JSON: ${e.message}`);
  }

  if (!args.outPrefix) {
    const ts = new Date().toISOString().replace(/[:.]/g, '-');
    args.outPrefix = `/tmp/crawler_search_${ts}`;
  }

  return args;
}

function runNode(scriptPath, scriptArgs) {
  return execFileSync('node', [scriptPath, ...scriptArgs], {
    encoding: 'utf8',
    maxBuffer: 20 * 1024 * 1024
  });
}

function safeJson(text, label) {
  try {
    return JSON.parse(text);
  } catch (e) {
    throw new Error(`${label} invalid JSON: ${e.message}`);
  }
}

function main() {
  const args = parseArgs(process.argv);
  const baseDir = path.dirname(new URL(import.meta.url).pathname);

  const collectPath = path.join(baseDir, 'collect.mjs');
  const deepResearchDir = '/root/.openclaw/skills/deep-research';
  const extractPath = path.join(deepResearchDir, 'extract_learnings.mjs');
  const reportPath = path.join(deepResearchDir, 'render_report.mjs');

  for (const p of [collectPath, extractPath, reportPath]) {
    if (!fs.existsSync(p)) throw new Error(`missing script: ${p}`);
  }

  const searchOut = `${args.outPrefix}.search.json`;
  const extractOut = `${args.outPrefix}.extract.json`;
  const reportOut = `${args.outPrefix}.report.md`;
  const finalOut = `${args.outPrefix}.final.json`;

  const searchStdout = runNode(collectPath, [
    '--queries', args.queries,
    '--engine', args.engine,
    '--mode', args.mode,
    '--max-results', String(args.maxResults),
    '--prefer-exa', String(args.preferExa),
    '--prefer-grok', String(args.preferGrok)
  ]);
  fs.writeFileSync(searchOut, searchStdout, 'utf8');

  const extractStdout = runNode(extractPath, [
    '--input', searchOut,
    '--question', args.question,
    '--mode', args.mode,
    '--max-learnings', String(args.maxLearnings)
  ]);
  fs.writeFileSync(extractOut, extractStdout, 'utf8');

  runNode(reportPath, [
    '--extract', extractOut,
    '--search', searchOut,
    '--out', reportOut
  ]);

  const searchJson = safeJson(searchStdout, 'collect output');
  const extractJson = safeJson(extractStdout, 'extract output');

  const summary = {
    ok: Boolean(searchJson?.ok) && Boolean(extractJson?.reflection),
    generatedAt: new Date().toISOString(),
    question: args.question,
    params: {
      engine: args.engine,
      mode: args.mode,
      maxResults: args.maxResults,
      maxLearnings: args.maxLearnings,
      preferExa: args.preferExa,
      preferGrok: args.preferGrok
    },
    reflection: extractJson.reflection,
    stats: {
      collect: searchJson.stats || {},
      extract: extractJson.stats || {},
      runtime: (searchJson.stats && searchJson.stats.runtime) ? searchJson.stats.runtime : {}
    },
    paths: {
      search: searchOut,
      extract: extractOut,
      report: reportOut,
      final: finalOut
    }
  };

  fs.writeFileSync(
    finalOut,
    JSON.stringify({ summary, search: searchJson, extract: extractJson, report: reportOut }, null, 2),
    'utf8'
  );

  process.stdout.write(JSON.stringify(summary, null, 2));
}

main();
