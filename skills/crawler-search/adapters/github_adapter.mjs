import { normalizeItem, clip } from './common.mjs';

function parseGithubUrl(url = '') {
  try {
    const u = new URL(url);
    const seg = u.pathname.split('/').filter(Boolean);
    if (seg.length < 2) return null;
    const owner = seg[0];
    const repo = seg[1].replace(/\.git$/i, '');
    return { owner, repo, seg };
  } catch {
    return null;
  }
}

async function fetchJson(url, headers = {}) {
  const resp = await fetch(url, { headers: { 'User-Agent': 'crawler-search', ...headers } });
  if (!resp.ok) throw new Error(`GitHub API ${resp.status} @ ${url}`);
  return resp.json();
}

function toSnippet(repo, readmeText = '') {
  const info = [
    repo?.description || '',
    Number.isFinite(repo?.stargazers_count) ? `stars:${repo.stargazers_count}` : '',
    Number.isFinite(repo?.forks_count) ? `forks:${repo.forks_count}` : '',
    repo?.language ? `lang:${repo.language}` : ''
  ].filter(Boolean).join(' | ');

  if (!readmeText) return clip(info, 320);
  return clip(`${info} | ${readmeText.replace(/\s+/g, ' ')}`, 320);
}

export async function collectWithGithubAdapter({ url }) {
  const parsed = parseGithubUrl(url);
  if (!parsed) throw new Error('invalid github url');

  const { owner, repo } = parsed;
  const apiRepo = `https://api.github.com/repos/${owner}/${repo}`;
  const repoJson = await fetchJson(apiRepo);

  let readmeText = '';
  try {
    const readmeResp = await fetch(`${apiRepo}/readme`, {
      headers: {
        'User-Agent': 'crawler-search',
        Accept: 'application/vnd.github.raw'
      }
    });
    if (readmeResp.ok) {
      readmeText = await readmeResp.text();
    }
  } catch {
    // ignore readme failure
  }

  return [
    normalizeItem(
      {
        title: repoJson.full_name || `${owner}/${repo}`,
        url: repoJson.html_url || url,
        snippet: toSnippet(repoJson, readmeText),
        content: readmeText ? readmeText.slice(0, 6000) : (repoJson.description || ''),
        metadata: {
          stars: repoJson.stargazers_count || 0,
          forks: repoJson.forks_count || 0,
          openIssues: repoJson.open_issues_count || 0,
          license: repoJson.license?.spdx_id || null,
          defaultBranch: repoJson.default_branch || null,
          updatedAt: repoJson.updated_at || null
        }
      },
      'github'
    )
  ];
}
