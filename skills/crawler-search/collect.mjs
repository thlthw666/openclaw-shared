#!/usr/bin/env node

import { detectQuerySource, isUrl } from './source_router.mjs';
import { getAdapter, runtimeCaps, hasAdapter } from './adapters/index.mjs';
import { asError } from './adapters/common.mjs';

function usageAndExit(msg, code = 1) {
  if (msg) console.error('[collect]', msg);
  console.error(
    'Usage: node collect.mjs --queries ' +
      "'[{\"query\":\"...\",\"researchGoal\":\"...\"}]'" +
      ' [--engine auto] [--mode quick|standard|deep] [--max-results 6] [--timeout-ms 15000] [--prefer-exa true|false] [--prefer-grok true|false]'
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
    queries: null,
    engine: 'auto',
    mode: 'standard',
    maxResults: 6,
    timeoutMs: 15000,
    preferExa: false,
    preferGrok: false
  };

  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];

    if (k === '--queries') {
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
    } else if (k === '--timeout-ms') {
      args.timeoutMs = Number.parseInt(v, 10);
      i++;
    } else if (k === '--prefer-exa') {
      args.preferExa = parseBool(v, false);
      i++;
    } else if (k === '--prefer-grok') {
      args.preferGrok = parseBool(v, false);
      i++;
    } else if (k === '--help' || k === '-h') {
      usageAndExit('', 0);
    } else {
      usageAndExit(`Unknown arg: ${k}`);
    }
  }

  if (!args.queries) usageAndExit('ERROR: --queries is required');

  try {
    args.queries = JSON.parse(args.queries);
  } catch (e) {
    usageAndExit(`ERROR: invalid --queries JSON: ${e.message}`);
  }

  if (!Array.isArray(args.queries) || args.queries.length === 0) {
    usageAndExit('ERROR: --queries must be non-empty array');
  }

  if (!['quick', 'standard', 'deep'].includes(args.mode)) {
    usageAndExit('ERROR: --mode must be quick|standard|deep');
  }

  if (!Number.isFinite(args.maxResults) || args.maxResults <= 0) {
    usageAndExit('ERROR: --max-results must be positive integer');
  }

  if (!Number.isFinite(args.timeoutMs) || args.timeoutMs <= 0) {
    usageAndExit('ERROR: --timeout-ms must be positive integer');
  }

  return args;
}

function normalizeQueryObject(q) {
  if (typeof q === 'string') return { query: q.trim(), researchGoal: '' };
  if (q && typeof q === 'object') {
    return {
      query: String(q.query || '').trim(),
      researchGoal: String(q.researchGoal || '').trim()
    };
  }
  return { query: '', researchGoal: '' };
}

function dedupe(items = []) {
  const m = new Map();
  for (const it of items) {
    const key = it.url || `${it.source}:${it.title}`;
    if (!key) continue;
    if (!m.has(key)) m.set(key, it);
  }
  return Array.from(m.values());
}

function firstCacheMeta(rows = []) {
  return rows?.[0]?.metadata?.cache || null;
}

function classifyOutcome(result = {}) {
  const source = result?.source || 'unknown';
  const cache = firstCacheMeta(result?.results || []);

  if (source === 'grok') {
    if (cache?.hit && cache?.stale && cache?.fallbackOnError) return 'grok_stale_cache_fallback';
    if (cache?.hit) return 'grok_fresh_cache';
    return 'grok_live';
  }
  if (source === 'grok->search') return 'search_fallback_after_grok';
  if (source === 'github->search') return 'search_fallback_after_github';
  if (source === 'exa->search') return 'search_fallback_after_exa';
  if (source === 'search') return 'search_live';
  if (String(source).includes('->web')) return 'web_fallback';
  return source;
}

function buildRuntimeStats(results = [], errors = []) {
  const outcomeBreakdown = {};
  const adapterBreakdown = {};
  const cache = {
    freshHits: 0,
    staleFallbackHits: 0,
    anyHits: 0
  };
  const fallback = {
    search: 0,
    web: 0,
    none: 0
  };

  let adapterLatencySum = 0;
  let adapterLatencyCount = 0;
  let adapterRuns = 0;

  for (const r of results) {
    const outcome = classifyOutcome(r);
    outcomeBreakdown[outcome] = (outcomeBreakdown[outcome] || 0) + 1;

    const cacheMeta = firstCacheMeta(r.results || []);
    if (cacheMeta?.hit) {
      cache.anyHits += 1;
      if (cacheMeta?.stale && cacheMeta?.fallbackOnError) cache.staleFallbackHits += 1;
      else cache.freshHits += 1;
    }

    if (String(r.source || '').includes('->search')) fallback.search += 1;
    else if (String(r.source || '').includes('->web')) fallback.web += 1;
    else fallback.none += 1;

    const adapters = r?.metrics?.adapters || [];
    for (const a of adapters) {
      adapterRuns += 1;
      const key = a.adapter || 'unknown';
      if (!adapterBreakdown[key]) adapterBreakdown[key] = { ok: 0, fail: 0, cacheHits: 0 };
      if (a.ok) adapterBreakdown[key].ok += 1;
      else adapterBreakdown[key].fail += 1;
      if (a.cacheHit) adapterBreakdown[key].cacheHits += 1;
      if (Number.isFinite(a.latencyMs)) {
        adapterLatencySum += a.latencyMs;
        adapterLatencyCount += 1;
      }
    }
  }

  return {
    outcomeBreakdown,
    cache,
    fallback,
    adapterRuns,
    avgAdapterLatencyMs: adapterLatencyCount ? Math.round((adapterLatencySum / adapterLatencyCount) * 100) / 100 : null,
    adapterBreakdown,
    errorTypes: errors.reduce((acc, e) => {
      const k = e?.errorType || 'unknown';
      acc[k] = (acc[k] || 0) + 1;
      return acc;
    }, {})
  };
}

async function callAdapter(name, payload) {
  if (!hasAdapter(name)) throw new Error(`adapter not found: ${name}`);
  const fn = getAdapter(name);
  const startedAt = Date.now();
  const rows = await fn(payload);
  return {
    rows: Array.isArray(rows) ? rows : [],
    latencyMs: Date.now() - startedAt,
    cacheHit: Boolean(Array.isArray(rows) && rows[0]?.metadata?.cache?.hit)
  };
}

function errorTypeFrom(err) {
  const msg = String(err?.message || err || '').toLowerCase();
  if (msg.includes('timeout') || msg.includes('aborted')) return 'timeout';
  if (msg.includes('401') || msg.includes('403') || msg.includes('unauthorized')) return 'auth';
  if (msg.includes('fetch') || msg.includes('network') || msg.includes('connect')) return 'network';
  if (msg.includes('json')) return 'parse';
  if (msg.includes('adapter not found')) return 'adapter';
  return 'unknown';
}

// Fallback policy for text queries:
// grok -> search
// exa -> search
// search -> no further text fallback here (adapter-specific fallback remains inside search.mjs)
function buildFallbackChain({ isURL, primary }) {
  if (isURL) return primary === 'web' ? [] : ['web'];
  if (primary === 'grok') return ['search'];
  if (primary === 'exa') return ['search'];
  if (primary === 'search') return [];
  return ['search'];
}

async function collectOne({ query, researchGoal }, args, caps, errors) {
  const isURL = isUrl(query);
  let primary = detectQuerySource(query, {
    preferExa: args.preferExa && caps.exa,
    preferGrok: args.preferGrok,
    engine: args.engine
  });

  // 自动降级：exa 无 key 时回退 search
  if (primary === 'exa' && !caps.exa) primary = 'search';

  const basePayload = {
    query,
    researchGoal,
    url: query,
    maxResults: args.maxResults,
    timeoutMs: args.timeoutMs,
    engine: args.engine,
    mode: args.mode
  };

  let collected = [];
  let source = primary;
  let fallbackLevel = 0;
  const adapterMetrics = [];

  const candidates = [primary, ...buildFallbackChain({ isURL, primary })];

  for (let idx = 0; idx < candidates.length; idx++) {
    const candidate = candidates[idx];
    try {
      const { rows, latencyMs, cacheHit } = await callAdapter(candidate, basePayload);
      collected = rows;
      fallbackLevel = idx;
      source = idx === 0 ? candidate : `${primary}->${candidate}`;
      adapterMetrics.push({ adapter: candidate, ok: true, latencyMs, fallbackLevel: idx, cacheHit });
      break;
    } catch (e) {
      const err = asError(e, candidate);
      const latencyMs = null;
      adapterMetrics.push({ adapter: candidate, ok: false, latencyMs, fallbackLevel: idx, errorType: errorTypeFrom(e) });
      errors.push({
        query,
        source: candidate,
        fallbackLevel: idx,
        errorType: errorTypeFrom(e),
        ...err
      });
    }
  }

  // 文本查询可叠加 exa 增量结果
  if (!isURL && args.preferExa && caps.exa && primary !== 'exa') {
    try {
      const { rows, latencyMs, cacheHit } = await callAdapter('exa', basePayload);
      collected = collected.concat(rows);
      adapterMetrics.push({ adapter: 'exa', ok: true, latencyMs, fallbackLevel: 'addon', cacheHit });
    } catch (e3) {
      adapterMetrics.push({ adapter: 'exa', ok: false, latencyMs: null, fallbackLevel: 'addon', errorType: errorTypeFrom(e3) });
      errors.push({ query, source: 'exa', fallbackLevel: 'addon', errorType: errorTypeFrom(e3), ...asError(e3, 'exa') });
    }
  }

  const rows = dedupe(collected).slice(0, args.maxResults);

  return {
    query,
    researchGoal,
    source,
    fallbackLevel,
    results: rows,
    metrics: {
      adapters: adapterMetrics
    }
  };
}

async function main() {
  const args = parseArgs(process.argv);
  const caps = await runtimeCaps();
  const errors = [];

  const normalized = args.queries.map(normalizeQueryObject).filter((x) => x.query);
  const results = [];

  for (const q of normalized) {
    const one = await collectOne(q, args, caps, errors);
    results.push(one);
  }

  const sourceBreakdown = {};
  let totalDocs = 0;
  for (const r of results) {
    const key = r.source || 'unknown';
    sourceBreakdown[key] = (sourceBreakdown[key] || 0) + 1;
    totalDocs += Array.isArray(r.results) ? r.results.length : 0;
  }

  const runtime = buildRuntimeStats(results, errors);

  const out = {
    ok: true,
    engine: 'crawler-search',
    generatedAt: new Date().toISOString(),
    caps,
    results,
    errors,
    stats: {
      queryCount: results.length,
      docCount: totalDocs,
      errorCount: errors.length,
      sourceBreakdown,
      runtime
    }
  };

  process.stdout.write(JSON.stringify(out, null, 2));
}

main().catch((e) => {
  const out = {
    ok: false,
    engine: 'crawler-search',
    error: e?.message || String(e)
  };
  process.stdout.write(JSON.stringify(out, null, 2));
  process.exit(1);
});
