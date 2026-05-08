import path from 'node:path';
import { runNodeJson, normalizeItem, clip } from './common.mjs';

const DEEP_RESEARCH_DIR = '/root/.openclaw/skills/deep-research';
const SEARCH_SCRIPT = path.join(DEEP_RESEARCH_DIR, 'search.mjs');

export async function collectWithSearchAdapter({ query, researchGoal = '', maxResults = 6, engine = 'auto' }) {
  const payload = JSON.stringify([{ query, researchGoal }]);
  const json = runNodeJson(SEARCH_SCRIPT, [
    '--queries', payload,
    '--engine', engine,
    '--max-results', String(maxResults)
  ]);

  const one = Array.isArray(json?.results) ? json.results[0] : null;
  const arr = Array.isArray(one?.results) ? one.results : [];

  return arr.map((x) =>
    normalizeItem(
      {
        title: x.title,
        url: x.url,
        snippet: clip(x.snippet || x.content || ''),
        content: x.content || '',
        score: Number.isFinite(x.finalScore) ? x.finalScore : x.score,
        metadata: {
          upstreamSource: x.source || json?.engine || 'search',
          category: one?.category || null
        }
      },
      'search'
    )
  );
}
