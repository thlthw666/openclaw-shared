import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { clip, normalizeItem, nowIso, runNodeJson, safeJsonParse } from './common.mjs';

const GROK_SCRIPT = '/root/.openclaw/skills/grok-search/scripts/grok_search.mjs';
const CACHE_DIR = '/tmp/openclaw/crawler-search-cache/grok';

function ensureDir(dir) {
  fs.mkdirSync(dir, { recursive: true });
}

function cachePathFor(key) {
  return path.join(CACHE_DIR, `${key}.json`);
}

function stableKey(payload = {}) {
  return crypto.createHash('sha1').update(JSON.stringify(payload)).digest('hex');
}

function ttlByMode(mode = 'standard') {
  if (mode === 'quick') return 3600;
  if (mode === 'deep') return 900;
  return 900;
}

function readCache(key, ttlSec, { allowStale = false } = {}) {
  try {
    const file = cachePathFor(key);
    if (!fs.existsSync(file)) return null;
    const raw = safeJsonParse(fs.readFileSync(file, 'utf8'), null);
    if (!raw?.savedAt || !Array.isArray(raw?.rows)) return null;
    const ageMs = Date.now() - new Date(raw.savedAt).getTime();
    if (!Number.isFinite(ageMs) || ageMs < 0) return null;
    const stale = ageMs > ttlSec * 1000;
    if (stale && !allowStale) return null;
    return { ...raw, stale, ageMs };
  } catch {
    return null;
  }
}

function writeCache(key, rows, meta = {}) {
  try {
    ensureDir(CACHE_DIR);
    fs.writeFileSync(cachePathFor(key), JSON.stringify({ savedAt: nowIso(), rows, meta }, null, 2), 'utf8');
  } catch {
    // cache failure should never break collection
  }
}

function markCacheRows(rows = [], cacheInfo = {}) {
  return rows.map((x) => ({
    ...x,
    metadata: {
      ...(x.metadata || {}),
      cache: {
        ...(x.metadata?.cache || {}),
        hit: true,
        savedAt: cacheInfo.savedAt,
        ttlSec: cacheInfo.ttlSec,
        mode: cacheInfo.mode,
        stale: Boolean(cacheInfo.stale),
        fallbackOnError: Boolean(cacheInfo.fallbackOnError),
        ageMs: cacheInfo.ageMs ?? null,
        reason: cacheInfo.reason || null
      }
    }
  }));
}

// Input:
// {
//   query: 'OpenClaw latest release',
//   researchGoal: '找版本变化',
//   maxResults: 5,
//   timeoutMs: 15000
// }
// Output item:
// {
//   title: '...',
//   url: 'https://...',
//   snippet: '...',
//   content: '...',
//   source: 'grok',
//   score: 0.88,
//   fetchedAt: '2026-03-17T...',
//   metadata: { mode: 'web', backend: 'smallai' }
// }

function normalizeUrl(raw = '') {
  const u = String(raw || '').trim();
  if (!u) return '';
  const m = u.match(/https?:\/\/\S+/);
  return m ? m[0].replace(/[)】》>,.;]+$/, '') : '';
}

function extractRows(json) {
  if (Array.isArray(json?.results)) return json.results;
  if (Array.isArray(json?.data)) return json.data;
  if (Array.isArray(json)) return json;
  return null;
}

function parseMarkdownBlocks(content = '') {
  const text = String(content || '').trim();
  if (!text) return [];

  const parts = text
    .split(/\n(?=\d+\.\s+\*\*(?:标题|Title)\*\*:)/)
    .map((x) => x.trim())
    .filter(Boolean);

  const rows = [];
  for (const part of parts) {
    const title = part.match(/\*\*(?:标题|Title)\*\*:\s*(.+)/i)?.[1]?.trim() || '';
    const url = normalizeUrl(part.match(/\*\*URL\*\*:\s*(.+)/i)?.[1] || '');
    const summary = (
      part.match(/\*\*(?:关键内容摘要|Key content summary|Summary)\*\*:\s*([\s\S]*?)(?:\n\s*\*\*(?:来源|Source)\*\*:|$)/i)?.[1] || ''
    ).trim();
    const sourceLabel = part.match(/\*\*(?:来源|Source)\*\*:\s*(.+)/i)?.[1]?.trim() || '';

    if (!title && !url && !summary) continue;
    rows.push({
      title,
      url,
      snippet: clip(summary),
      content: summary,
      metadata: { sourceLabel }
    });
  }

  return rows;
}

function rowsFromAnnotations(json = {}) {
  const annotations = Array.isArray(json?.annotations) ? json.annotations : [];
  return annotations
    .filter((x) => x?.url)
    .map((x) => ({
      title: x.title || x.url,
      url: normalizeUrl(x.url),
      snippet: '',
      content: '',
      metadata: { annotation: true }
    }));
}

function fallbackRowFromContent(query, content = '') {
  const url = normalizeUrl(content);
  if (!content) return [];
  return [{
    title: query,
    url,
    snippet: clip(content),
    content,
    metadata: { synthesizedFromContent: true }
  }];
}

export async function collectWithGrokAdapter({ query, researchGoal = '', maxResults = 6, timeoutMs = 15000, mode = 'standard' }) {
  const effectiveMax = mode === 'quick' ? Math.min(maxResults, 3) : maxResults;
  const effectiveTimeoutMs = mode === 'quick' ? Math.min(timeoutMs, 15000) : timeoutMs;
  const timeoutSec = Math.max(1, Math.ceil(effectiveTimeoutMs / 1000));
  const ttlSec = ttlByMode(mode);
  const cacheKey = stableKey({ query, researchGoal, mode, maxResults: effectiveMax });
  const freshCache = readCache(cacheKey, ttlSec);
  if (freshCache) {
    return markCacheRows(freshCache.rows.slice(0, effectiveMax), {
      savedAt: freshCache.savedAt,
      ttlSec,
      mode,
      stale: false,
      fallbackOnError: false,
      ageMs: freshCache.ageMs,
      reason: 'fresh-cache'
    });
  }

  const staleCache = readCache(cacheKey, ttlSec, { allowStale: true });

  let json;
  try {
    json = runNodeJson(GROK_SCRIPT, [
      query,
      '--web',
      '--max', String(effectiveMax),
      '--json',
      '--timeout', String(timeoutSec)
    ]);
  } catch (err) {
    if (staleCache) {
      return markCacheRows(staleCache.rows.slice(0, effectiveMax), {
        savedAt: staleCache.savedAt,
        ttlSec,
        mode,
        stale: true,
        fallbackOnError: true,
        ageMs: staleCache.ageMs,
        reason: String(err?.message || err).slice(0, 200)
      });
    }
    throw err;
  }

  if (json?.error) {
    if (staleCache) {
      return markCacheRows(staleCache.rows.slice(0, effectiveMax), {
        savedAt: staleCache.savedAt,
        ttlSec,
        mode,
        stale: true,
        fallbackOnError: true,
        ageMs: staleCache.ageMs,
        reason: json.error
      });
    }
    throw new Error(`[grok-adapter] ${json.error}`);
  }

  let rows = extractRows(json);
  if (!Array.isArray(rows)) rows = [];
  if (rows.length === 0) rows = rowsFromAnnotations(json);
  if (rows.length === 0) rows = parseMarkdownBlocks(json?.content || '');
  if (rows.length === 0) rows = fallbackRowFromContent(query, json?.content || '');

  if (!Array.isArray(rows) || rows.length === 0) {
    throw new Error('[grok-adapter] invalid JSON output from grok_search.mjs');
  }

  const normalizedRows = rows.slice(0, effectiveMax).map((x) => normalizeItem({
    title: x.title || x.name || query,
    url: normalizeUrl(x.url || ''),
    snippet: clip(x.snippet || x.summary || x.content || ''),
    content: x.content || x.summary || json?.content || '',
    score: Number.isFinite(x.score) ? x.score : null,
    metadata: {
      backend: json?.backend || x?.backend || null,
      mode: json?.mode || 'web',
      requestedModel: json?.requestedModel || null,
      resolvedModel: json?.resolvedModel || null,
      model: json?.model || null,
      researchGoal,
      cache: { hit: false, savedAt: nowIso(), ttlSec, mode, stale: false, fallbackOnError: false, reason: null },
      ...(x.metadata || {})
    }
  }, 'grok'));

  writeCache(cacheKey, normalizedRows, { query, researchGoal, mode, effectiveMax });
  return normalizedRows;
}
