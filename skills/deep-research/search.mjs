#!/usr/bin/env node
// search.mjs — Deep Research search engine layer
// 支持：Bocha / SearXNG / Tavily / auto 回退；按查询返回结构化结果 + errors
// 本版增强：相关性打分、低质量自动回退、噪音域名抑制、质量指标输出

import fs from 'node:fs';

const log = (...args) => console.error('[search]', ...args);
const OPENCLAW_CONFIG = '/root/.openclaw/openclaw.json';
const PRIMARY_GROK_PROVIDER = 'zhizengzeng';
const FALLBACK_GROK_PROVIDER = 'qiniu';
const DEFAULT_GROK_BASE_URL = 'https://api.zhizengzeng.com/v1';

const FINANCIAL_KEYWORDS = [
  '价格', '行情', '期货', '股票', '市值', '营收', '财报', '走势',
  '涨跌', '供需', '库存', '产能', '开工率', '大宗商品', '现货',
  '基差', '持仓', '交割', '合约', '均价', '报价', '成交',
  '利润', '毛利', '净利', '估值', '市盈率', 'pe', 'pb',
  'price', 'market', 'futures', 'stock', 'revenue', 'trend',
  'commodity', 'trading', 'forecast'
];

const FINANCIAL_SITES_ZH = [
  'eastmoney.com',
  '100ppi.com',
  'mysteel.com',
  'xueqiu.com',
  'hexun.com',
  'sina.com.cn'
];

const FINANCIAL_SITES_EN = [
  'tradingeconomics.com',
  'chemanalyst.com',
  'procurementresource.com',
  'intratec.us',
  'reuters.com',
  'bloomberg.com'
];

const COST_KEYWORDS = ['成本', '利润', '煤价', '天然气', '价差', '传导', 'cost', 'margin', 'coal', 'gas'];

const COST_SITES_ZH = [
  '100ppi.com',
  'mysteel.com',
  'sina.com.cn',
  'eastmoney.com',
  'mofcom.gov.cn'
];

const TRUSTED_GENERAL_DOMAINS = [
  'gov.cn',
  'ndrc.gov.cn',
  'stats.gov.cn',
  'customs.gov.cn',
  'mofcom.gov.cn',
  'eastmoney.com',
  '100ppi.com',
  'mysteel.com',
  'sina.com.cn',
  'cctv.com',
  'xinhua.net'
];

const NOISE_DOMAINS = [
  'zhihu.com',
  'iqiyi.com',
  'tianqi.com',
  'chinesecalendaronline.com',
  'wannianli',
  'baike.baidu.com'
];

const TOKEN_STOPWORDS = new Set([
  '最新', '最近', '中国', '国内', '今年', '明年', '以及', '相关', '情况', '分析', '数据',
  'latest', 'recent', 'china', 'chinese', 'analysis', 'data', 'report'
]);

function usageAndExit(msg, code = 1) {
  if (msg) log(msg);
  log(
    'Usage: node search.mjs --queries \'' +
      '[{"query":"...","researchGoal":"..."}]' +
      '\' [--engine auto|grok|bocha|searxng|tavily] [--lang zh|en] [--max-results 5] [--category auto|general|financial] [--timeout-ms 10000] [--min-relevance-ratio 0.45] [--min-relevance-score 0.20]'
  );
  process.exit(code);
}

function parseArgs(argv) {
  const args = {
    queries: null,
    engine: 'auto',
    lang: 'zh',
    maxResults: 5,
    category: 'auto',
    timeoutMs: 10000,
    minRelevanceRatio: 0.45,
    minRelevanceScore: 0.2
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
    } else if (k === '--lang') {
      args.lang = v;
      i++;
    } else if (k === '--max-results') {
      args.maxResults = Number.parseInt(v, 10);
      i++;
    } else if (k === '--category') {
      args.category = v;
      i++;
    } else if (k === '--timeout-ms') {
      args.timeoutMs = Number.parseInt(v, 10);
      i++;
    } else if (k === '--min-relevance-ratio') {
      args.minRelevanceRatio = Number.parseFloat(v);
      i++;
    } else if (k === '--min-relevance-score') {
      args.minRelevanceScore = Number.parseFloat(v);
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
    usageAndExit(`ERROR: --queries is not valid JSON: ${e.message}`);
  }

  if (!Array.isArray(args.queries) || args.queries.length === 0) {
    usageAndExit('ERROR: --queries must be a non-empty array');
  }

  if (!['auto', 'grok', 'bocha', 'searxng', 'tavily'].includes(args.engine)) {
    usageAndExit('ERROR: --engine must be one of auto|grok|bocha|searxng|tavily');
  }

  if (!['auto', 'general', 'financial'].includes(args.category)) {
    usageAndExit('ERROR: --category must be one of auto|general|financial');
  }

  if (!Number.isFinite(args.maxResults) || args.maxResults <= 0) {
    usageAndExit('ERROR: --max-results must be a positive integer');
  }

  if (!Number.isFinite(args.timeoutMs) || args.timeoutMs <= 0) {
    usageAndExit('ERROR: --timeout-ms must be a positive integer');
  }

  if (!Number.isFinite(args.minRelevanceRatio) || args.minRelevanceRatio < 0 || args.minRelevanceRatio > 1) {
    usageAndExit('ERROR: --min-relevance-ratio must be a number in [0,1]');
  }

  if (!Number.isFinite(args.minRelevanceScore) || args.minRelevanceScore < 0 || args.minRelevanceScore > 1) {
    usageAndExit('ERROR: --min-relevance-score must be a number in [0,1]');
  }

  args.maxResults = Math.min(args.maxResults, 20);
  return args;
}

function hasChinese(text) {
  return /[\u4e00-\u9fff]/.test(text || '');
}

function getDomain(rawUrl = '') {
  try {
    return new URL(rawUrl).hostname.toLowerCase();
  } catch {
    return '';
  }
}

function domainMatches(domain, patterns) {
  return patterns.some((p) => domain === p || domain.endsWith(`.${p}`));
}

function detectCategory(query, explicitCategory) {
  if (explicitCategory && explicitCategory !== 'auto') return explicitCategory;
  const lower = (query || '').toLowerCase();

  for (const kwRaw of FINANCIAL_KEYWORDS) {
    const kw = kwRaw.toLowerCase();
    const isAsciiWord = /^[a-z]+$/.test(kw);
    if (isAsciiWord && kw.length <= 2) {
      // 仅对短英文关键词（如 pe/pb）用单词边界，避免误伤 openai 这类字符串
      const re = new RegExp(`\\b${kw}\\b`, 'i');
      if (re.test(lower)) return 'financial';
    } else if (lower.includes(kw)) {
      return 'financial';
    }
  }

  return 'general';
}

function normalizeQueryObject(q) {
  if (typeof q === 'string') return { query: q, researchGoal: '' };
  if (q && typeof q === 'object') {
    return {
      query: String(q.query || '').trim(),
      researchGoal: String(q.researchGoal || '').trim()
    };
  }
  return { query: '', researchGoal: '' };
}

function dedupeByUrl(items) {
  const map = new Map();
  for (const item of items) {
    if (!item?.url) continue;
    if (!map.has(item.url)) {
      map.set(item.url, item);
      continue;
    }
    const prev = map.get(item.url);
    const prevScore = Number.isFinite(prev.finalScore) ? prev.finalScore : (Number.isFinite(prev.score) ? prev.score : -Infinity);
    const currScore = Number.isFinite(item.finalScore) ? item.finalScore : (Number.isFinite(item.score) ? item.score : -Infinity);
    if (currScore > prevScore) map.set(item.url, item);
  }
  return Array.from(map.values());
}

function normalizeSearxResult(result) {
  return {
    title: result?.title || '',
    url: result?.url || '',
    snippet: result?.content || result?.snippet || '',
    score: Number.isFinite(result?.score) ? result.score : null,
    source: 'searxng'
  };
}

function normalizeTavilyResult(result) {
  return {
    title: result?.title || '',
    url: result?.url || '',
    snippet: result?.content || '',
    score: Number.isFinite(result?.score) ? result.score : null,
    source: 'tavily'
  };
}

function normalizeBochaResult(result) {
  return {
    title: result?.name || result?.title || '',
    url: result?.url || result?.link || '',
    snippet: result?.summary || result?.snippet || result?.description || '',
    score: Number.isFinite(result?.score) ? result.score : null,
    source: 'bocha'
  };
}

function extractIntentTokens(query, researchGoal) {
  const src = `${query || ''} ${researchGoal || ''}`
    .toLowerCase()
    .replace(/site:[^\s]+/g, ' ');

  const roughTokens = src
    .split(/[\s,，。;；:：|/()\[\]{}"'“”‘’]+/)
    .map((t) => t.trim())
    .filter(Boolean);

  const cleaned = [];
  for (const t of roughTokens) {
    if (TOKEN_STOPWORDS.has(t)) continue;
    if (/^\d{4}$/.test(t)) continue;
    if (/^[a-z0-9]+$/.test(t) && t.length < 3) continue;
    if (!/^[a-z0-9]+$/.test(t) && t.length < 2) continue;
    cleaned.push(t);
  }

  return Array.from(new Set(cleaned)).slice(0, 12);
}

function tokenMatch(token, text) {
  if (!token) return false;
  if (/^[a-z0-9-]+$/i.test(token)) {
    const esc = token.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const re = new RegExp(`\\b${esc}\\b`, 'i');
    return re.test(text);
  }
  return text.includes(token);
}

function getTrustedDomainsByCategory(category) {
  if (category === 'financial') {
    return [...new Set([...TRUSTED_GENERAL_DOMAINS, ...FINANCIAL_SITES_ZH, ...FINANCIAL_SITES_EN])];
  }
  return TRUSTED_GENERAL_DOMAINS;
}

function scoreRelevance(item, context) {
  const domain = getDomain(item.url);
  const text = `${item.title || ''} ${item.snippet || ''} ${item.url || ''}`.toLowerCase();
  const tokens = context.intentTokens;

  let matched = 0;
  for (const t of tokens) {
    if (tokenMatch(t, text)) matched += 1;
  }

  const tokenBase = matched / Math.max(1, Math.min(tokens.length, 6));
  const trusted = domainMatches(domain, context.trustedDomains);
  const noisy = domainMatches(domain, NOISE_DOMAINS);
  // Grok results are LLM-curated with live search, give baseline relevance boost
  const isGrok = item.source === 'grok';

  let finalScore = tokenBase;
  if (isGrok) finalScore = Math.max(finalScore, 0.35);
  if (trusted) finalScore += 0.12;
  if (noisy && tokenBase < 0.34) finalScore -= 0.25;

  finalScore = Math.max(0, Math.min(1, finalScore));

  return {
    ...item,
    domain,
    matchedTokens: matched,
    relevanceScore: Number(finalScore.toFixed(4)),
    trustedDomain: trusted,
    noiseDomain: noisy,
    finalScore: Number(finalScore.toFixed(4))
  };
}

function qualityMetrics(scoredItems, args) {
  const n = scoredItems.length;
  if (n === 0) {
    return {
      total: 0,
      relevantCount: 0,
      relevanceRatio: 0,
      trustedDomainRatio: 0,
      maxDomainRatio: 0
    };
  }

  const relevantCount = scoredItems.filter((x) => x.relevanceScore >= args.minRelevanceScore).length;
  const trustedCount = scoredItems.filter((x) => x.trustedDomain).length;

  const domainCnt = new Map();
  for (const x of scoredItems) {
    const d = x.domain || 'unknown';
    domainCnt.set(d, (domainCnt.get(d) || 0) + 1);
  }
  const maxDomainRatio = Math.max(...domainCnt.values()) / n;

  return {
    total: n,
    relevantCount,
    relevanceRatio: Number((relevantCount / n).toFixed(4)),
    trustedDomainRatio: Number((trustedCount / n).toFixed(4)),
    maxDomainRatio: Number(maxDomainRatio.toFixed(4))
  };
}

function filterAndRankItems(items, context, args) {
  const scored = items.map((it) => scoreRelevance(it, context));
  const metrics = qualityMetrics(scored, args);

  let kept = scored.filter((x) => x.relevanceScore >= args.minRelevanceScore);
  if (kept.length === 0) {
    // 防止完全无结果：保留最相关的前 2 条，便于上层继续诊断
    kept = [...scored]
      .sort((a, b) => b.relevanceScore - a.relevanceScore)
      .slice(0, 2);
  }

  kept.sort((a, b) => {
    if (b.finalScore !== a.finalScore) return b.finalScore - a.finalScore;
    const as = Number.isFinite(a.score) ? a.score : -Infinity;
    const bs = Number.isFinite(b.score) ? b.score : -Infinity;
    return bs - as;
  });

  return {
    items: dedupeByUrl(kept),
    metrics
  };
}

function shouldFallbackByQuality(rawItems, context, args, engineLabel = 'engine') {
  const scored = rawItems.map((it) => scoreRelevance(it, context));
  const m = qualityMetrics(scored, args);

  if (m.total === 0) return `${engineLabel}_empty`;
  if (m.relevanceRatio < args.minRelevanceRatio) return `${engineLabel}_low_relevance:${m.relevanceRatio}`;
  if (m.maxDomainRatio >= 0.88 && m.trustedDomainRatio < 0.2) return `${engineLabel}_domain_concentration:${m.maxDomainRatio}`;
  return null;
}

async function fetchWithTimeout(url, opts = {}, timeoutMs = 10000) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    return await fetch(url, { ...opts, signal: controller.signal });
  } finally {
    clearTimeout(timer);
  }
}

function getSearxBaseUrl() {
  return (process.env.SEARXNG_BASE_URL || 'http://127.0.0.1:18080').replace(/\/$/, '');
}

function getTavilyEndpoint() {
  const raw = (process.env.TAVILY_BASE_URL || 'https://api.tavily.com').replace(/\/$/, '');
  if (raw.endsWith('/search')) return raw;
  return `${raw}/search`;
}

function getBochaEndpoint() {
  const raw = (process.env.BOCHA_BASE_URL || 'https://api.bochaai.com').replace(/\/$/, '');
  if (raw.endsWith('/v1/web-search')) return raw;
  if (raw.endsWith('/v1')) return `${raw}/web-search`;
  return `${raw}/v1/web-search`;
}

async function searchViaSearx(query, { lang, maxResults, timeoutMs }) {
  const base = getSearxBaseUrl();
  const u = new URL(`${base}/search`);
  u.searchParams.set('q', query);
  u.searchParams.set('format', 'json');
  if (lang) u.searchParams.set('language', lang);

  const resp = await fetchWithTimeout(u.toString(), {}, timeoutMs);
  if (!resp.ok) {
    throw new Error(`SearXNG HTTP ${resp.status}`);
  }

  const data = await resp.json();
  const rows = Array.isArray(data?.results) ? data.results : [];

  return rows
    .map(normalizeSearxResult)
    .filter((r) => r.url)
    .slice(0, Math.max(maxResults * 2, maxResults));
}

async function searchViaTavily(query, { maxResults, timeoutMs }) {
  const apiKey = process.env.TAVILY_API_KEY;
  if (!apiKey) throw new Error('TAVILY_API_KEY is not set');

  const endpoint = getTavilyEndpoint();
  const resp = await fetchWithTimeout(
    endpoint,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        api_key: apiKey,
        query,
        max_results: Math.max(maxResults * 2, maxResults),
        search_depth: 'advanced',
        include_answer: false,
        include_raw_content: false
      })
    },
    timeoutMs
  );

  if (!resp.ok) {
    const txt = await resp.text().catch(() => '');
    throw new Error(`Tavily HTTP ${resp.status}${txt ? `: ${txt.slice(0, 200)}` : ''}`);
  }

  const data = await resp.json();
  const rows = Array.isArray(data?.results) ? data.results : [];

  return rows
    .map(normalizeTavilyResult)
    .filter((r) => r.url)
    .slice(0, Math.max(maxResults * 2, maxResults));
}

async function searchViaBocha(query, { maxResults, timeoutMs }) {
  const apiKey = process.env.BOCHA_API_KEY;
  if (!apiKey) throw new Error('BOCHA_API_KEY is not set');

  const freshness = process.env.BOCHA_FRESHNESS || 'noLimit';
  const endpoint = getBochaEndpoint();
  const resp = await fetchWithTimeout(
    endpoint,
    {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${apiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        query,
        summary: true,
        count: Math.max(maxResults * 2, maxResults),
        page: 1,
        freshness
      })
    },
    timeoutMs
  );

  if (!resp.ok) {
    const txt = await resp.text().catch(() => '');
    throw new Error(`Bocha HTTP ${resp.status}${txt ? `: ${txt.slice(0, 200)}` : ''}`);
  }

  const data = await resp.json();
  const rows =
    (Array.isArray(data?.data?.webPages?.value) && data.data.webPages.value) ||
    (Array.isArray(data?.webPages?.value) && data.webPages.value) ||
    (Array.isArray(data?.data?.items) && data.data.items) ||
    (Array.isArray(data?.items) && data.items) ||
    [];

  return rows
    .map(normalizeBochaResult)
    .filter((r) => r.url)
    .slice(0, Math.max(maxResults * 2, maxResults));
}

function normalizeGrokResult(result) {
  return {
    title: result?.title || '',
    url: result?.url || result?.link || '',
    snippet: result?.snippet || result?.summary || result?.content || '',
    score: Number.isFinite(result?.score) ? result.score : null,
    source: 'grok'
  };
}

const GROK_MODEL_ALIAS_MAP = {
  'zhizengzeng/grok-4.1-fast': 'grok-4.1-fast',
  'qiniu/grok-4.1-fast': 'grok-4.1-fast',
  'grok-4-1-fast': 'grok-4.1-fast',
  // 兼容历史配置
  'zhizengzeng/grok-4-1-fast-non-reasoning': 'grok-4-1-fast-non-reasoning',
  'qiniu/grok-4-1-fast-non-reasoning': 'grok-4-1-fast-non-reasoning'
};

function readOpenClawConfig() {
  try {
    if (!fs.existsSync(OPENCLAW_CONFIG)) return null;
    return JSON.parse(fs.readFileSync(OPENCLAW_CONFIG, 'utf8'));
  } catch {
    return null;
  }
}

function normalizeChatCompletionsEndpoint(rawBaseOrEndpoint) {
  const raw = String(rawBaseOrEndpoint || '').trim().replace(/\/+$/, '');
  if (!raw) return '';
  if (raw.endsWith('/chat/completions')) return raw;
  if (raw.endsWith('/v1')) return `${raw}/chat/completions`;
  return `${raw}/v1/chat/completions`;
}

function getGrokBackendFromProvider(providerName) {
  const cfg = readOpenClawConfig();
  const provider = cfg?.models?.providers?.[providerName];
  if (!provider?.apiKey || !provider?.baseUrl) return null;
  return {
    backend: providerName,
    endpoint: normalizeChatCompletionsEndpoint(provider.baseUrl),
    apiKey: String(provider.apiKey).trim()
  };
}

function resolveGrokBackend() {
  const envApiKey = String(process.env.GROK_API_KEY || '').trim();
  const envBaseOrEndpoint = String(process.env.GROK_BASE_URL || '').trim();

  if (envApiKey) {
    // 显式环境变量优先；若未给 baseUrl，默认回退到智增增 endpoint。
    const endpoint = normalizeChatCompletionsEndpoint(envBaseOrEndpoint || DEFAULT_GROK_BASE_URL);
    return { backend: 'env-grok', endpoint, apiKey: envApiKey };
  }

  const preferred = getGrokBackendFromProvider(PRIMARY_GROK_PROVIDER);
  if (preferred) return preferred;

  const fallback = getGrokBackendFromProvider(FALLBACK_GROK_PROVIDER);
  if (fallback) return fallback;

  return null;
}

function normalizeGrokModel(modelRaw) {
  const model = String(modelRaw || '').trim();
  if (!model) return 'grok-4.1-fast';
  if (GROK_MODEL_ALIAS_MAP[model]) return GROK_MODEL_ALIAS_MAP[model];
  if (model.includes('/')) {
    const tail = model.split('/').pop();
    return GROK_MODEL_ALIAS_MAP[tail] || tail;
  }
  return model;
}

async function searchViaGrok(query, { maxResults, timeoutMs }) {
  const grokBackend = resolveGrokBackend();
  if (!grokBackend) {
    throw new Error(`${PRIMARY_GROK_PROVIDER}/qiniu provider 与 GROK_API_KEY 均未配置`);
  }

  const preferredModel = process.env.GROK_MODEL || 'grok-4.1-fast';
  const modelCandidates = Array.from(new Set([
    preferredModel,
    `${PRIMARY_GROK_PROVIDER}/grok-4.1-fast`,
    `${FALLBACK_GROK_PROVIDER}/grok-4.1-fast`,
    'grok-4.1-fast',
    // 兼容旧渠道命名，放在后备顺位
    `${PRIMARY_GROK_PROVIDER}/grok-4-1-fast-non-reasoning`,
    `${FALLBACK_GROK_PROVIDER}/grok-4-1-fast-non-reasoning`,
    'grok-4-1-fast-non-reasoning'
  ].map(normalizeGrokModel).filter(Boolean)));
  const endpoint = grokBackend.endpoint;
  const isZh = hasChinese(query);
  // Grok LLM search needs more time than traditional API search
  const grokTimeout = Math.max(timeoutMs, 25000);

  const systemPrompt = isZh
    ? `搜索网络，返回与查询最相关的${maxResults}条结果。直接输出JSON数组，禁止任何前言、解释或markdown标记。格式：[{"title":"标题","url":"https://完整URL","snippet":"50-100字摘要含关键数据"}]`
    : `Search the web, return ${maxResults} most relevant results. Output ONLY a JSON array, no preamble, no explanation, no markdown. Format: [{"title":"Title","url":"https://full-url","snippet":"50-100 word summary with key data"}]`;

  const parseGrokContent = (content) => {
    // Try to parse structured JSON results from Grok's response
    let items = [];
    try {
      // Strip markdown code block if present
      let cleaned = content.replace(/^```(?:json)?\s*\n?/i, '').replace(/\n?```\s*$/i, '').trim();
      // Try direct parse first
      let parsed;
      try {
        parsed = JSON.parse(cleaned);
      } catch {
        // Find JSON array within text (Grok often adds preamble before the array)
        const arrStart = cleaned.indexOf('[');
        const arrEnd = cleaned.lastIndexOf(']');
        if (arrStart !== -1 && arrEnd > arrStart) {
          parsed = JSON.parse(cleaned.slice(arrStart, arrEnd + 1));
        }
      }
      if (Array.isArray(parsed)) {
        items = parsed.map(normalizeGrokResult).filter((r) => r.url || r.snippet);
      }
    } catch {
      // JSON parse failed — extract URLs from content and build synthetic results
      const urlRegex = /https?:\/\/[^\s)>\]"'，。）]+/g;
      const urls = [...new Set((content.match(urlRegex) || []))];

      if (urls.length > 0) {
        // Split content by numbered items (1. 2. 3. etc) or bullet points
        const sections = content.split(/\n\s*(?:\d+[\.\)、]|\*|-)\s+/).filter(Boolean);
        items = urls.slice(0, maxResults).map((url, i) => normalizeGrokResult({
          title: '',
          url,
          snippet: (sections[i] || '').replace(/https?:\/\/[^\s]+/g, '').trim().slice(0, 300)
        }));
      }

      // Always include the full content as a synthetic result for learnings extraction
      if (content.length > 50) {
        items.push(normalizeGrokResult({
          title: `Grok Search Summary: ${query.slice(0, 60)}`,
          url: '',
          snippet: content.slice(0, 1000)
        }));
      }
    }

    return items.slice(0, Math.max(maxResults * 2, maxResults));
  };

  let lastError = null;
  for (let i = 0; i < modelCandidates.length; i += 1) {
    const model = modelCandidates[i];
    const isLastModel = i === modelCandidates.length - 1;
    try {
      const resp = await fetchWithTimeout(
        endpoint,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${grokBackend.apiKey}`
          },
          body: JSON.stringify({
            model,
            messages: [
              { role: 'system', content: systemPrompt },
              { role: 'user', content: query }
            ],
            search_parameters: { mode: 'on', sources: [{ type: 'web' }] },
            stream: false,
            max_tokens: 4096,
            temperature: 0.1
          })
        },
        grokTimeout
      );

      if (!resp.ok) {
        const txt = await resp.text().catch(() => '');
        throw new Error(`Grok HTTP ${resp.status} (model: ${model})${txt ? `: ${txt.slice(0, 200)}` : ''}`);
      }

      const data = await resp.json();
      const content = (data.choices?.[0]?.message?.content || '').trim();
      return parseGrokContent(content);
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      lastError = err instanceof Error ? err : new Error(msg);
      if (!isLastModel) {
        log(`Grok model ${model} failed, retrying fallback model: ${modelCandidates[i + 1]} (${msg})`);
      }
    }
  }

  throw lastError || new Error('Grok search failed');
}

async function searchOneQuery(query, opts, context) {
  const { engine } = opts;

  if (engine === 'grok') {
    const raw = await searchViaGrok(query, opts);
    return { engineUsed: 'grok', rawItems: raw, fallbackReason: null };
  }

  if (engine === 'bocha') {
    const raw = await searchViaBocha(query, opts);
    return { engineUsed: 'bocha', rawItems: raw, fallbackReason: null };
  }

  if (engine === 'searxng') {
    const raw = await searchViaSearx(query, opts);
    return { engineUsed: 'searxng', rawItems: raw, fallbackReason: null };
  }

  if (engine === 'tavily') {
    const raw = await searchViaTavily(query, opts);
    return { engineUsed: 'tavily', rawItems: raw, fallbackReason: null };
  }

  // auto：优先 Grok（若可解析出 provider 或 GROK_API_KEY）-> Bocha -> SearXNG -> Tavily
  let grokReason = null;
  if (resolveGrokBackend()) {
    try {
      const grokRaw = await searchViaGrok(query, opts);
      const reason = shouldFallbackByQuality(grokRaw, context, opts, 'grok');
      if (!reason) {
        return { engineUsed: 'grok', rawItems: grokRaw, fallbackReason: null };
      }
      grokReason = reason;
      log(`Grok quality fallback: ${query} (${reason})`);
    } catch (e) {
      grokReason = `grok_error:${e.message || String(e)}`;
      log(`Grok failed, fallback to Bocha/SearXNG/Tavily: ${query} (${e.message || String(e)})`);
    }
  }

  let bochaReason = null;
  if (process.env.BOCHA_API_KEY) {
    try {
      const bochaRaw = await searchViaBocha(query, opts);
      const reason = shouldFallbackByQuality(bochaRaw, context, opts, 'bocha');
      if (!reason) {
        return { engineUsed: 'bocha', rawItems: bochaRaw, fallbackReason: null };
      }
      bochaReason = reason;
      log(`Bocha quality fallback: ${query} (${reason})`);
    } catch (e) {
      bochaReason = `bocha_error:${e.message || String(e)}`;
      log(`Bocha failed, fallback to SearXNG/Tavily: ${query} (${e.message || String(e)})`);
    }
  }

  let searxRaw = [];
  try {
    searxRaw = await searchViaSearx(query, opts);
    const reason = shouldFallbackByQuality(searxRaw, context, opts, 'searx');
    if (!reason) {
      return { engineUsed: 'searxng', rawItems: searxRaw, fallbackReason: [grokReason, bochaReason].filter(Boolean).join(' -> ') || null };
    }

    log(`SearXNG quality fallback: ${query} (${reason})`);
    const tavilyRaw = await searchViaTavily(query, opts);
    const merged = dedupeByUrl([...tavilyRaw, ...searxRaw.slice(0, 2)]);
    const chainReason = [grokReason, bochaReason, reason].filter(Boolean).join(' -> ') || reason;
    return { engineUsed: 'searxng+tavily', rawItems: merged, fallbackReason: chainReason };
  } catch (e) {
    log(`SearXNG failed, fallback to Tavily: ${query} (${e.message})`);
    const tavilyRaw = await searchViaTavily(query, opts);
    const chainReason = [grokReason, bochaReason, 'searx_error'].filter(Boolean).join(' -> ');
    return { engineUsed: 'tavily', rawItems: tavilyRaw, fallbackReason: chainReason };
  }
}

function buildSubQueries(baseQuery, category) {
  const q = baseQuery.trim();
  if (!q) return [];
  if (category !== 'financial') return [q];
  if (/\bsite:/i.test(q)) return [q];

  const out = [q];

  const sites = hasChinese(q) ? FINANCIAL_SITES_ZH : FINANCIAL_SITES_EN;
  out.push(...sites.slice(0, 3).map((s) => `${q} site:${s}`));

  const lower = q.toLowerCase();
  const isCostQuery = COST_KEYWORDS.some((k) => lower.includes(k));

  if (isCostQuery && hasChinese(q)) {
    out.push(
      `${q} 煤价 传导`,
      `${q} 天然气 传导`,
      `${q} 尿素 利润 修复`,
      ...COST_SITES_ZH.slice(0, 3).map((s) => `${q} site:${s}`)
    );
  }

  return Array.from(new Set(out));
}

async function runOneTask(task, args) {
  const category = detectCategory(task.query, args.category);
  const subQueries = buildSubQueries(task.query, category);
  const gathered = [];
  const subErrors = [];
  const engineUsedSet = new Set();
  const fallbackReasons = [];

  const trustedDomains = getTrustedDomainsByCategory(category);
  const intentTokens = extractIntentTokens(task.query, task.researchGoal);
  const context = { category, trustedDomains, intentTokens };

  for (const sq of subQueries) {
    try {
      const { engineUsed, rawItems, fallbackReason } = await searchOneQuery(sq, args, context);
      engineUsedSet.add(engineUsed);
      if (fallbackReason) fallbackReasons.push({ subQuery: sq, reason: fallbackReason });

      const { items: filteredItems } = filterAndRankItems(rawItems, context, args);
      gathered.push(...filteredItems.map((it) => ({ ...it, subQuery: sq })));
    } catch (e) {
      subErrors.push({ subQuery: sq, error: e.message || String(e) });
    }
  }

  let items = dedupeByUrl(gathered);

  items.sort((a, b) => {
    if (b.finalScore !== a.finalScore) return b.finalScore - a.finalScore;
    const sa = Number.isFinite(a.score) ? a.score : -Infinity;
    const sb = Number.isFinite(b.score) ? b.score : -Infinity;
    return sb - sa;
  });

  items = items.slice(0, args.maxResults);

  const qMetrics = qualityMetrics(items, args);

  return {
    query: task.query,
    researchGoal: task.researchGoal,
    category,
    intentTokens,
    engineUsed: Array.from(engineUsedSet),
    subQueries,
    quality: {
      relevanceRatio: qMetrics.relevanceRatio,
      relevantCount: qMetrics.relevantCount,
      trustedDomainRatio: qMetrics.trustedDomainRatio,
      maxDomainRatio: qMetrics.maxDomainRatio,
      fallbackReasons
    },
    results: items,
    subErrors
  };
}

async function main() {
  const args = parseArgs(process.argv);
  const normalizedTasks = args.queries
    .map(normalizeQueryObject)
    .filter((x) => x.query);

  if (normalizedTasks.length === 0) {
    usageAndExit('ERROR: all query entries are empty after normalization');
  }

  const results = [];
  const errors = [];

  for (const task of normalizedTasks) {
    try {
      const row = await runOneTask(task, args);
      if (row.subErrors.length > 0) {
        errors.push(
          ...row.subErrors.map((e) => ({
            query: task.query,
            subQuery: e.subQuery,
            error: e.error
          }))
        );
      }
      results.push(row);
    } catch (e) {
      errors.push({ query: task.query, error: e.message || String(e) });
      results.push({
        query: task.query,
        researchGoal: task.researchGoal,
        category: detectCategory(task.query, args.category),
        intentTokens: extractIntentTokens(task.query, task.researchGoal),
        engineUsed: [],
        subQueries: [task.query],
        quality: {
          relevanceRatio: 0,
          relevantCount: 0,
          trustedDomainRatio: 0,
          maxDomainRatio: 0,
          fallbackReasons: []
        },
        results: [],
        subErrors: [{ subQuery: task.query, error: e.message || String(e) }]
      });
    }
  }

  const payload = {
    ok: errors.length === 0,
    engine: args.engine,
    lang: args.lang,
    maxResults: args.maxResults,
    thresholds: {
      minRelevanceRatio: args.minRelevanceRatio,
      minRelevanceScore: args.minRelevanceScore
    },
    generatedAt: new Date().toISOString(),
    results,
    errors
  };

  process.stdout.write(JSON.stringify(payload, null, 2));
}

main().catch((err) => {
  const payload = {
    ok: false,
    engine: null,
    generatedAt: new Date().toISOString(),
    results: [],
    errors: [{ error: err?.message || String(err) }]
  };
  process.stdout.write(JSON.stringify(payload, null, 2));
  process.exitCode = 1;
});
