#!/usr/bin/env node
// run_pipeline.mjs
// 一键执行：search -> extract -> 汇总输出

import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const log = (...args) => console.error('[pipeline]', ...args);

function usageAndExit(msg, code = 1) {
  if (msg) log(msg);
  log('Usage: node run_pipeline.mjs --question "..." --queries "[...]" [--engine auto|bocha|searxng|tavily] [--max-results 6] [--mode deep] [--max-learnings 14] [--out-prefix /tmp/dr_run]');
  process.exit(code);
}

function parseArgs(argv) {
  const args = {
    question: '',
    queries: null,
    engine: 'auto',
    lang: 'zh',
    maxResults: 6,
    mode: 'deep',
    maxLearnings: 14,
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
    } else if (k === '--lang') {
      args.lang = v;
      i++;
    } else if (k === '--max-results') {
      args.maxResults = Number.parseInt(v, 10);
      i++;
    } else if (k === '--mode') {
      args.mode = v;
      i++;
    } else if (k === '--max-learnings') {
      args.maxLearnings = Number.parseInt(v, 10);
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
  if (!['auto', 'bocha', 'searxng', 'tavily'].includes(args.engine)) usageAndExit('ERROR: --engine must be auto|bocha|searxng|tavily');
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
    args.outPrefix = `/tmp/deep_research_${ts}`;
  }

  return args;
}

function runNode(scriptPath, scriptArgs) {
  return execFileSync('node', [scriptPath, ...scriptArgs], {
    encoding: 'utf8',
    maxBuffer: 20 * 1024 * 1024
  });
}

function safeParseJson(text, label) {
  try {
    return JSON.parse(text);
  } catch (e) {
    throw new Error(`${label} is not valid JSON: ${e.message}`);
  }
}

function main() {
  const args = parseArgs(process.argv);
  const baseDir = path.dirname(new URL(import.meta.url).pathname);
  const searchPath = path.join(baseDir, 'search.mjs');
  const extractPath = path.join(baseDir, 'extract_learnings.mjs');
  const reportPath = path.join(baseDir, 'render_report.mjs');

  if (!fs.existsSync(searchPath)) throw new Error(`search.mjs not found: ${searchPath}`);
  if (!fs.existsSync(extractPath)) throw new Error(`extract_learnings.mjs not found: ${extractPath}`);
  if (!fs.existsSync(reportPath)) throw new Error(`render_report.mjs not found: ${reportPath}`);

  const searchOut = `${args.outPrefix}.search.json`;
  const extractOut = `${args.outPrefix}.extract.json`;
  const reportOut = `${args.outPrefix}.report.md`;
  const finalOut = `${args.outPrefix}.final.json`;

  const searchStdout = runNode(searchPath, [
    '--queries', args.queries,
    '--engine', args.engine,
    '--lang', args.lang,
    '--max-results', String(args.maxResults)
  ]);
  fs.writeFileSync(searchOut, searchStdout, 'utf8');

  const extractStdout = runNode(extractPath, [
    '--input', searchOut,
    '--question', args.question,
    '--mode', args.mode,
    '--max-learnings', String(args.maxLearnings)
  ]);
  fs.writeFileSync(extractOut, extractStdout, 'utf8');

  const searchJson = safeParseJson(searchStdout, 'search output');
  const extractJson = safeParseJson(extractStdout, 'extract output');

  runNode(reportPath, [
    '--extract', extractOut,
    '--search', searchOut,
    '--out', reportOut
  ]);

  const summary = {
    ok: Boolean(searchJson?.ok) && Boolean(extractJson?.reflection),
    generatedAt: new Date().toISOString(),
    question: args.question,
    params: {
      engine: args.engine,
      maxResults: args.maxResults,
      mode: args.mode,
      maxLearnings: args.maxLearnings
    },
    reflection: extractJson.reflection,
    stats: extractJson.stats,
    paths: {
      search: searchOut,
      extract: extractOut,
      report: reportOut,
      final: finalOut
    }
  };

  fs.writeFileSync(finalOut, JSON.stringify({ summary, search: searchJson, extract: extractJson, report: reportOut }, null, 2), 'utf8');
  process.stdout.write(JSON.stringify(summary, null, 2));
}

main();
