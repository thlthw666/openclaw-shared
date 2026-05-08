import { normalizeItem, clip } from './common.mjs';

const EXA_ENDPOINT = process.env.EXA_BASE_URL || 'https://api.exa.ai/search';

export function hasExaKey() {
  return Boolean(process.env.EXA_API_KEY);
}

export async function collectWithExaAdapter({ query, maxResults = 6, useAutoprompt = true }) {
  if (!hasExaKey()) throw new Error('EXA_API_KEY is missing');

  const resp = await fetch(EXA_ENDPOINT, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'x-api-key': process.env.EXA_API_KEY
    },
    body: JSON.stringify({
      query,
      numResults: Math.max(1, Math.min(maxResults, 10)),
      useAutoprompt,
      type: 'auto'
    })
  });

  if (!resp.ok) {
    const text = await resp.text();
    throw new Error(`Exa HTTP ${resp.status}: ${text.slice(0, 200)}`);
  }

  const json = await resp.json();
  const arr = Array.isArray(json?.results) ? json.results : [];

  return arr.map((x) =>
    normalizeItem(
      {
        title: x.title || x.url || '',
        url: x.url || '',
        snippet: clip(x.text || x.highlight || x.summary || ''),
        content: x.text || '',
        score: Number.isFinite(x.score) ? x.score : null,
        metadata: {
          publishedDate: x.publishedDate || null,
          author: x.author || null
        }
      },
      'exa'
    )
  );
}
