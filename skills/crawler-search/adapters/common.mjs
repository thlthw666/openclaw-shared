import { execFileSync } from 'node:child_process';

export function nowIso() {
  return new Date().toISOString();
}

export function clip(text = '', n = 320) {
  const t = String(text || '').replace(/\s+/g, ' ').trim();
  return t.length > n ? `${t.slice(0, n)}…` : t;
}

export function normalizeItem(raw = {}, source = 'unknown') {
  return {
    title: raw.title || '',
    url: raw.url || '',
    snippet: raw.snippet || '',
    content: raw.content || '',
    source,
    score: Number.isFinite(raw.score) ? raw.score : null,
    fetchedAt: raw.fetchedAt || nowIso(),
    metadata: raw.metadata || {}
  };
}

export function safeJsonParse(text, fallback = null) {
  try {
    return JSON.parse(text);
  } catch {
    return fallback;
  }
}

export function runNodeJson(scriptPath, args = [], maxBufferMb = 20) {
  const out = execFileSync('node', [scriptPath, ...args], {
    encoding: 'utf8',
    maxBuffer: maxBufferMb * 1024 * 1024
  });
  return JSON.parse(out);
}

export function runCmdText(cmd, args = [], maxBufferMb = 20) {
  return execFileSync(cmd, args, {
    encoding: 'utf8',
    maxBuffer: maxBufferMb * 1024 * 1024
  });
}

export function asError(err, source = 'unknown') {
  return {
    source,
    message: err?.message || String(err),
    stack: err?.stack ? String(err.stack).split('\n').slice(0, 2).join('\n') : undefined
  };
}
