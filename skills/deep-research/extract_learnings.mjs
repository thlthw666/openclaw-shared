#!/usr/bin/env node
// extract_learnings.mjs
// 从 search.mjs 的 JSON 结果中提取结构化 learnings + followUpQuestions + reflection

import fs from 'node:fs';

const log = (...args) => console.error('[extract]', ...args);

function usageAndExit(msg, code = 1) {
  if (msg) log(msg);
  log('Usage: node extract_learnings.mjs --input <search.json> --question "..." [--mode quick|standard|deep] [--max-learnings 20]');
  process.exit(code);
}

function parseArgs(argv) {
  const args = {
    input: '',
    question: '',
    mode: 'standard',
    maxLearnings: 20
  };

  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];
    if (k === '--input') {
      args.input = v;
      i++;
    } else if (k === '--question') {
      args.question = v;
      i++;
    } else if (k === '--mode') {
      args.mode = v;
      i++;
    } else if (k === '--max-learnings') {
      args.maxLearnings = Number.parseInt(v, 10);
      i++;
    } else if (k === '--help' || k === '-h') {
      usageAndExit('', 0);
    } else {
      usageAndExit(`Unknown arg: ${k}`);
    }
  }

  if (!args.input) usageAndExit('ERROR: --input is required');
  if (!args.question) usageAndExit('ERROR: --question is required');
  if (!['quick', 'standard', 'deep'].includes(args.mode)) usageAndExit('ERROR: --mode must be quick|standard|deep');
  if (!Number.isFinite(args.maxLearnings) || args.maxLearnings <= 0) usageAndExit('ERROR: --max-learnings must be positive');
  return args;
}

function safeReadJson(path) {
  try {
    return JSON.parse(fs.readFileSync(path, 'utf8'));
  } catch (e) {
    usageAndExit(`ERROR: failed to parse input JSON: ${e.message}`);
  }
}

function domainOf(url = '') {
  try {
    return new URL(url).hostname.toLowerCase();
  } catch {
    return '';
  }
}

function protectVersionDots(text = '') {
  return String(text || '').replace(/\bv?\d+(?:\.\d+)+(?:-[a-z0-9.]+)?\b/gi, (m) => m.replace(/\./g, '__DOT__'));
}

function splitSentences(text = '') {
  const protectedText = protectVersionDots(text);

  return protectedText
    .replace(/\s+/g, ' ')
    .split(/(?<=[。！？.!?；;])\s*/)
    .map((s) => s.replace(/__DOT__/g, '.').trim())
    .filter(Boolean);
}

function hasDataSignal(text = '') {
  return /(\d|%|万吨|元\/吨|亿美元|同比|环比|年|月|日|增速|区间|开工率|产量|需求量|v\d+|版本|发布|release|github|stars?|forks?|downloads?|npm|benchmark|latency|cost|docs?)/i.test(text);
}

function inferResearchProfile(question = '', searchJson = {}) {
  const rows = Array.isArray(searchJson?.results) ? searchJson.results : [];
  const text = [
    question,
    ...rows.map((r) => r?.query || ''),
    ...rows.flatMap((r) => (Array.isArray(r?.results) ? r.results : []).slice(0, 3).map((x) => `${x?.title || ''} ${x?.snippet || ''}`))
  ].join(' ').toLowerCase();

  const softwareHints = /(openclaw|github|repo|repository|release|changelog|npm|docs|documentation|mcp|agent|adapter|workflow|integration|benchmark|eval|stars|forks|downloads|version|版本|发布|架构)/i;
  if (softwareHints.test(text)) return 'software';

  const commodityHints = /(价格|现货|期货|主力合约|基差|元\/吨|开工率|产能|产量|出口|配额|海关|煤价|天然气|利润|成本|尿素|甲醇|原油|铁矿石|pta|纯碱)/i;
  if (commodityHints.test(text)) return 'commodity';

  return 'generic';
}

function canonicalizePriceSentence(s = '') {
  const priceMatch = s.match(/基准价(?:为|是)?\s*(\d+(?:\.\d+)?)/);
  if (!priceMatch) return s;

  const dateMatch = s.match(/(\d{4}-\d{2}-\d{2}|\d{1,2}月\d{1,2}日)/);
  const candidates = ['尿素', '甲醇', '原油', '焦煤', '铁矿石', '聚乙烯', 'PVC', 'PP', 'PTA'];
  const subject = candidates.find((x) => s.includes(x)) || '';

  return `${subject ? `${subject}` : ''}基准价约${priceMatch[1]}元/吨${dateMatch ? `（${dateMatch[1]}）` : ''}。`;
}

function normalizeComparableText(text = '') {
  return String(text || '')
    .toLowerCase()
    .replace(/\*+/g, ' ')
    .replace(/[^\p{L}\p{N}]+/gu, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function isQueryEchoTitle(title = '', query = '') {
  const t = normalizeComparableText(title);
  const q = normalizeComparableText(query);
  if (!t || !q) return false;
  return t === q || q.includes(t) || t.includes(q);
}

function stripSoftwareQueryEchoPrefix(text = '', title = '', query = '') {
  let s = String(text || '');
  if (!isQueryEchoTitle(title, query)) return s;
  const escaped = String(title || '').replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  s = s.replace(new RegExp(`^\\s*${escaped}\\s*[。.!?：:|｜-]*\\s*`, 'u'), '');
  s = s.replace(/^\d+\.\s*/u, '');
  return s;
}

function cleanStructuredContent(text = '') {
  return String(text || '')
    .replace(/<grok:render[\s\S]*?<\/grok:render>/g, ' ')
    .replace(/<argument[\s\S]*?<\/argument>/g, ' ')
    .replace(/\r/g, '')
    .replace(/\*+/g, ' ')
    .trim();
}

function extractContentSummaryBlocks(content = '') {
  const cleaned = cleanStructuredContent(content);
  const matches = [...cleaned.matchAll(/关键内容摘要\s*[:：]\s*([\s\S]*?)(?=(?:\n\s*来源\s*[:：]|\n\s*\d+\.\s*标题\s*[:：]|\n\s*备注\s*[:：]|$))/gu)];
  return matches.map((m) => m[1].replace(/\s+/g, ' ').trim()).filter(Boolean);
}

function normalizeLearning(text = '') {
  let s = text
    .replace(/\s+/g, ' ')
    .replace(/[【】]/g, '')
    .replace(/^[-•*\]\[\s:：]+/, '')
    .replace(/^(来源|作者|摘要|免责声明)[:：].*$/i, '')
    .trim();

  // 去掉导航和抓取噪音
  s = s
    .replace(/打印文章\)\|关闭文章\)/g, ' ')
    .replace(/#{1,6}\s*\[\s*相关商品\s*\]/g, ' ')
    .replace(/[]/g, ' ')
    .replace(/\(\d{2}-\d{2}\s+\d{2}:\d{2}\)/g, ' ')
    .replace(/^\*+\s*以下是关于.+?最新搜索结果[^：:]*[:：]\*+\s*/u, '')
    .replace(/^以下是关于.+?最新搜索结果[^：:]*[:：]\s*/u, '')
    .replace(/\*+\s*以下是关于.+?最新搜索结果[^：:]*[:：]\*+/gu, ' ')
    .replace(/以下是关于.+?最新搜索结果[^：:]*[:：]/gu, ' ')
    .replace(/^\d+\.\s*\*+标题\*+[:：]\s*.*?\*+URL\*+[:：]\s*https?:\/\/\S+\s*\*+关键内容摘要\*+[:：]\s*/u, '')
    .replace(/^\d+\.\s*标题[:：]\s*.*?URL[:：]\s*https?:\/\/\S+\s*关键内容摘要[:：]\s*/u, '')
    .replace(/\*+标题\*+[:：]/gu, ' ')
    .replace(/标题[:：]/gu, ' ')
    .replace(/\*+URL\*+[:：]/gu, ' ')
    .replace(/URL[:：]/gu, ' ')
    .replace(/\*+关键内容摘要\*+[:：]/gu, ' ')
    .replace(/关键内容摘要[:：]/gu, ' ')
    .replace(/https?:\/\/\S+/g, ' ')
    .replace(/\*{1,}/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();

  // 去掉前导数字碎片（常见于行情表抓取）
  s = s
    .replace(/^[0-9.]+\s*元\/?吨\s*/i, '')
    .replace(/^\d{2}-\d{2}\s*/i, '')
    .replace(/^\d+\s+/, '')
    .trim();

  // 去掉标题噪音前缀
  s = s.replace(/^#{1,6}\s*/, '');

  // 对“基准价”句式进行归一化，提升可读性
  s = canonicalizePriceSentence(s);

  // 修正常见格式噪音
  s = s
    .replace(/-{2,}/g, '，')
    .replace(/([。！？!?])\1+/g, '$1')
    .replace(/\s*[.。]{2,}\s*$/, '。')
    .replace(/(\d+)\.$/, '$1')
    .replace(/\s+$/, '');

  if (s && !/[。！？!?]$/.test(s)) s = `${s}。`;

  // 太长时截断，保证 learning 紧凑（1-2句）
  if (s.length > 130) s = `${s.slice(0, 130)}…`;

  return s;
}

function isLikelyTruncatedSentence(s = '') {
  const t = s.trim();
  if (!t) return true;

  const tail = t.replace(/[。！？!?]+$/, '');

  // 同比/环比/增减但无单位，且以数字截断
  if (/(同比|环比|增长|下降|增幅|降幅)/.test(tail) && /\d+$/.test(tail) && !/(%|％|万吨|元\/吨|亿元|倍|个百分点)$/.test(tail)) {
    return true;
  }

  // 关键指标“为XX”但缺单位，通常为截断
  if (/(出口量|产量|价格|开工率|配额|利润|成本|需求量).{0,8}为\d+$/.test(tail) && !/(万吨|元\/吨|%|％|亿元|吨|个点)$/.test(tail)) {
    return true;
  }

  // 比例类数字缺百分号
  if (/(占比|占总需求量|比例).{0,6}\d+$/.test(tail) && !/(%|％)$/.test(tail)) {
    return true;
  }

  // 明显未闭合或残片
  if ((t.match(/\[/g) || []).length !== (t.match(/\]/g) || []).length) return true;
  if ((t.match(/\(/g) || []).length !== (t.match(/\)/g) || []).length) return true;

  // 句尾出现孤立标点，通常是截断噪声
  if (/\s[.。]\s*$/.test(t) || /[“”"']\s*[.。]\s*$/.test(t) || /\.。$/.test(t)) return true;

  return false;
}

function canonicalDedupKey(text = '') {
  return text
    .replace(/（\d{4}-\d{2}-\d{2}）/g, '')
    .replace(/（\d{1,2}月\d{1,2}日）/g, '')
    .replace(/\d{4}-\d{2}-\d{2}/g, '')
    .replace(/\d{1,2}月\d{1,2}日/g, '')
    .replace(/[0-9.%％]+/g, '')
    .replace(/[，。,\.\-—:：;；（）()\[\]\s]/g, '')
    .slice(0, 60);
}

function isBadSentence(s = '') {
  const t = s.toLowerCase();
  if (!t) return true;

  if (t.includes('免责声明') || t.includes('版权所有') || t.includes('联系我们')) return true;
  if (t.includes('打印文章') || t.includes('关闭文章') || t.includes('相关商品')) return true;
  if (t.includes('上一篇') || t.includes('下一篇') || t.includes('更多>')) return true;
  if (t.includes('文章来源') || t.includes('版权声明')) return true;
  if (t.includes('内期表') || t.includes('价格表-') || t.includes('行情中心') || t.includes('主力合约价格表')) return true;
  if (t.includes('首页 名企 数据 农药 肥料 特肥 种子 农服')) return true;
  if (t.includes('作者：') && t.includes('据海关统计')) return true;

  if (t.startsWith('http://') || t.startsWith('https://')) return true;
  if (/^\W+$/.test(t)) return true;
  if (/^[\d\s\-–—.,，:：;；]+$/.test(t)) return true;
  if (/\)\|/.test(t) || /\|\)/.test(t)) return true;
  if ((t.match(/\|/g) || []).length >= 3) return true;
  if (/\|\s*\d+\s*\|/.test(t)) return true;

  return false;
}

function extractIntentTokens(question = '', query = '') {
  const raw = `${question} ${query}`
    .toLowerCase()
    .split(/[\s,，。;；:：|/()\[\]{}"'“”‘’]+/)
    .map((t) => t.trim())
    .filter(Boolean);

  const stop = new Set(['最新', '中国', '国内', '目前', '今年', '明年', '一下', '请', '深度', '搜索', '行情', '趋势']);
  const out = [];
  for (const t of raw) {
    if (stop.has(t)) continue;
    if (/^\d{4}$/.test(t)) continue;
    if (/^[a-z0-9]+$/i.test(t) && t.length < 3) continue;
    if (!/^[a-z0-9]+$/i.test(t) && t.length < 2) continue;
    out.push(t);
  }
  return [...new Set(out)].slice(0, 12);
}

function containsAnyToken(text = '', tokens = []) {
  const lower = text.toLowerCase();
  for (const t of tokens) {
    if (!t) continue;
    const tt = t.toLowerCase();
    if (/^[a-z0-9-]+$/i.test(tt)) {
      const esc = tt.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      const re = new RegExp(`\\b${esc}\\b`, 'i');
      if (re.test(lower)) return true;
    } else if (lower.includes(tt)) {
      return true;
    }
  }
  return false;
}

function pickSubjectTokens(tokens = []) {
  const generic = new Set([
    '价格', '现货价格', '基准价', '期货', '主力合约', '基差',
    '产能', '产量', '开工率', '需求', '工业需求', '农业需求',
    '出口', '配额', '海关', '政策', '最新', '走势', '趋势',
    '中国', '国内', '市场', '发展',
    '测试', '验证', '集成', '接入', '整合', '推进',
    'crawler-search', 'deep-research', 'grok', 'adapter', 'skill', '技能',
    '是否可通过', '增强可得性', '用grok搜索'
  ]);

  return tokens.filter((t) => {
    if (!t || t.length < 2) return false;
    if (generic.has(t)) return false;
    if (/^\d+$/.test(t)) return false;
    return true;
  });
}

function hasConflictingCommodity(sentence = '', subjectTokens = []) {
  if (subjectTokens.length === 0) return false;

  const commodityWords = ['尿素', '棉花', '新疆棉', '甲醇', '原油', '铁矿石', '螺纹钢', 'PTA', '纯碱', '焦煤', '黄金', '白银', '铜', '铝'];
  const text = sentence.toLowerCase();
  const subjectSet = new Set(subjectTokens.map((x) => x.toLowerCase()));

  const hit = commodityWords.filter((w) => text.includes(w.toLowerCase()));
  if (hit.length === 0) return false;

  // 命中商品词，但都不属于当前主题时视为冲突
  return hit.some((w) => !subjectSet.has(w.toLowerCase()));
}

function sentenceScore(sentence, tokens) {
  const s = sentence.toLowerCase();
  let hit = 0;
  for (const t of tokens) {
    if (!t) continue;
    if (s.includes(t.toLowerCase())) hit += 1;
  }
  let score = hit;
  if (hasDataSignal(sentence)) score += 2;
  if (sentence.length >= 20 && sentence.length <= 180) score += 1;
  return score;
}

function softwareSignalBonus(sentence = '', url = '') {
  const text = `${sentence} ${url}`.toLowerCase();
  let bonus = 0;

  if (/(github|releases|npm|docs|documentation|official|changelog)/i.test(text)) bonus += 2;
  if (/(agent|adapter|workflow|router|integration|plugin|architecture|mcp|cron|dashboard|security)/i.test(text)) bonus += 2;
  if (/(benchmark|eval|latency|performance|cost|downloads|stars|forks)/i.test(text)) bonus += 2;
  if (sentence.length >= 35 && sentence.length <= 220) bonus += 1;

  return bonus;
}

function inferSoftwareFacet(text = '') {
  const s = String(text || '').toLowerCase();
  if (/(benchmark|eval|latency|performance|cost|速度|性能|费用|downloads|stars|forks)/i.test(s)) return 'benchmark_cost';
  if (/(agent|adapter|workflow|router|integration|plugin|architecture|mcp|dashboard|security|cron|ollama|sglang|vllm)/i.test(s)) return 'architecture';
  if (/(official|docs|documentation|blog|report|github|npm|releases|changelog)/i.test(s)) return 'evidence';
  if (/(release|版本|发布|tag|latest|v\d+)/i.test(s)) return 'release_version';
  return 'other';
}

function rankSoftwareLearningCandidate(candidate = {}) {
  let score = Number(candidate.rankScore || 0);
  if (!candidate.isTitleOnly) score += 5;
  if (candidate.facet === 'architecture') score += 4;
  if (candidate.facet === 'benchmark_cost') score += 4;
  if (candidate.facet === 'evidence') score += 2;
  if (candidate.facet === 'release_version') score += 1;
  return score;
}

function selectSoftwareLearnings(pool = [], limit = 20) {
  const sorted = [...pool].sort((a, b) => rankSoftwareLearningCandidate(b) - rankSoftwareLearningCandidate(a));
  const richSources = new Set(sorted.filter((x) => !x.isTitleOnly).map((x) => x.source || ''));
  const selected = [];
  const textKeys = new Set();
  const sourceFacets = new Set();
  const facets = new Set();

  function tryPush(candidate, { requireNewFacet = false, allowTitleOnly = true } = {}) {
    if (!candidate) return false;
    const key = canonicalDedupKey(candidate.text);
    const sourceFacetKey = `${candidate.source || ''}::${candidate.facet || 'other'}`;
    if (!key || textKeys.has(key)) return false;
    if (!allowTitleOnly && candidate.isTitleOnly) return false;
    if (candidate.isTitleOnly && richSources.has(candidate.source || '')) return false;
    if (requireNewFacet && candidate.facet !== 'other' && facets.has(candidate.facet)) return false;
    if (sourceFacets.has(sourceFacetKey)) return false;
    if (selected.some((x) => x.source === candidate.source && (x.text.includes(candidate.text) || candidate.text.includes(x.text)))) return false;
    selected.push(candidate);
    textKeys.add(key);
    sourceFacets.add(sourceFacetKey);
    if (candidate.facet && candidate.facet !== 'other') facets.add(candidate.facet);
    return true;
  }

  for (const candidate of sorted) {
    if (selected.length >= limit) break;
    tryPush(candidate, { requireNewFacet: true, allowTitleOnly: false });
  }

  for (const candidate of sorted) {
    if (selected.length >= limit) break;
    tryPush(candidate, { requireNewFacet: false, allowTitleOnly: false });
  }

  for (const candidate of sorted) {
    if (selected.length >= limit) break;
    tryPush(candidate, { requireNewFacet: false, allowTitleOnly: true });
  }

  return selected.slice(0, limit);
}

function getProfileSignals(profile = 'generic') {
  if (profile === 'commodity') {
    return {
      coreSignal: /(尿素|期货|基差|产能|产量|开工率|需求|出口|配额|价格|元\/吨|主力合约|利润|成本|煤价|天然气)/,
      lowInfoSignal: /(商品报价动态|主力基差图|主力基差表|价格对比图)/,
      hardDataSignal: /(基准价|上涨|下跌|同比|环比|元\/吨|万吨|开工率|产量|出口|配额|利润|成本)/
    };
  }

  if (profile === 'software') {
    return {
      coreSignal: /(openclaw|github|release|版本|发布|tag|npm|docs|documentation|mcp|agent|adapter|workflow|benchmark|eval|stars?|forks?|downloads?|integration|架构)/i,
      lowInfoSignal: /(welcome|home page|登录|sign in|learn more)/i,
      hardDataSignal: /(v\d+|\d{4}\.\d+|版本|发布|release|stars?|forks?|downloads?|benchmark|eval|latency|cost|docs?|github|npm)/i
    };
  }

  return {
    coreSignal: /(官方|研究|报告|文档|博客|发布|版本|github|docs|benchmark|eval|download|数据|报告|integration|architecture|workflow)/i,
    lowInfoSignal: /(welcome|home page|登录|sign in|learn more)/i,
    hardDataSignal: /(\d|%|官方|研究|报告|版本|发布|github|docs|benchmark|eval|download|数据)/i
  };
}

function buildLearnings(searchJson, question, maxLearnings = 20, profile = 'generic') {
  const rows = Array.isArray(searchJson?.results) ? searchJson.results : [];
  const learnings = [];
  const textSet = new Set();
  const { coreSignal, lowInfoSignal, hardDataSignal } = getProfileSignals(profile);

  for (const row of rows) {
    const query = row?.query || '';
    const tokens = extractIntentTokens(question, query);
    const queryTokens = extractIntentTokens('', query);
    const questionTokens = extractIntentTokens(question, '');
    const subjectTokens = [
      ...pickSubjectTokens(queryTokens),
      ...pickSubjectTokens(questionTokens)
    ].filter((t, i, arr) => arr.indexOf(t) === i).slice(0, 4);
    const anchorTokens = [
      ...subjectTokens,
      ...tokens.filter((t) => t && t.length >= 2)
    ].filter((t, i, arr) => arr.indexOf(t) === i).slice(0, 6);
    const items = Array.isArray(row?.results) ? row.results : [];

    const candidatePool = [];
    for (const item of items) {
      const title = item?.title || '';
      const snippet = item?.snippet || '';
      const content = item?.content || '';
      const url = item?.url || '';
      const domain = domainOf(url);
      const contentSummaryBlocks = extractContentSummaryBlocks(content);

      const rawCandidates = contentSummaryBlocks.length > 0
        ? [...contentSummaryBlocks]
        : [
            ...splitSentences(`${title}。${snippet}`),
            snippet ? String(snippet).trim() : '',
            title && snippet ? `${title}。${snippet}` : ''
          ].filter(Boolean);

      const candidates = rawCandidates
        .filter((s) => !isBadSentence(s))
        .map((s) => {
          let sc = sentenceScore(s, tokens);
          const ns = s.replace(/\s+/g, ' ').trim().replace(/[。！？!?]+$/u, '');
          const nt = (title || '').replace(/\s+/g, ' ').trim().replace(/[。！？!?]+$/u, '');
          const isTitleOnly = Boolean(ns && nt && ns === nt);

          if (isTitleOnly && ns.length >= 24) sc += 1;
          if (isTitleOnly && ns.length < 20) sc -= 1;
          if (profile === 'software') sc += softwareSignalBonus(s, url);

          return { s, score: sc, isTitleOnly };
        })
        .sort((a, b) => b.score - a.score);

      const rankedCandidates = [
        ...candidates.filter((x) => x.score >= 5 && x.s.length >= 24 && x.s.length <= 220),
        ...candidates.filter((x) => x.score >= 3 && !(x.score >= 5 && x.s.length >= 24 && x.s.length <= 220)),
        ...candidates.filter((x) => x.score < 3)
      ];

      const acceptedTexts = [];
      const acceptedFacets = new Set();
      const maxPerItem = profile === 'software' ? 2 : 1;

      for (const cand of rankedCandidates) {
        if (
          profile === 'software'
          && cand.isTitleOnly
          && rankedCandidates.some((other) => !other.isTitleOnly && other.score >= 3)
        ) continue;

        const candidateText = profile === 'software'
          ? stripSoftwareQueryEchoPrefix(cand.s, title, query)
          : cand.s;
        const learningText = normalizeLearning(candidateText);
        if (!learningText || learningText.length < 12) continue;
        if (profile === 'software' && cand.isTitleOnly && learningText.length < 24) continue;
        if (isLikelyTruncatedSentence(learningText)) continue;

        const contextText = `${learningText} ${title} ${url}`;
        if (subjectTokens.length > 0 && !containsAnyToken(contextText, subjectTokens)) continue;
        if (subjectTokens.length > 0 && hasConflictingCommodity(learningText, subjectTokens)) continue;
        if (subjectTokens.length === 0 && anchorTokens.length > 0 && !containsAnyToken(contextText, anchorTokens)) continue;

        const good = hasDataSignal(learningText) || (item?.relevanceScore ?? 0) >= 0.7;
        if (!good) continue;
        if (!coreSignal.test(learningText) && (item?.relevanceScore ?? 0) < 0.85) continue;
        if (lowInfoSignal.test(learningText) && !hardDataSignal.test(learningText)) continue;

        const facet = profile === 'software' ? inferSoftwareFacet(learningText) : 'default';
        const dedup = canonicalDedupKey(learningText);
        if (acceptedTexts.some((x) => canonicalDedupKey(x) === dedup)) continue;
        if (profile === 'software' && acceptedFacets.has(facet) && facet !== 'other') continue;
        if (profile === 'software' && cand.isTitleOnly && acceptedTexts.length > 0) continue;

        acceptedTexts.push(learningText);
        acceptedFacets.add(facet);
        candidatePool.push({
          text: learningText,
          source: url,
          domain,
          score: item?.relevanceScore ?? 0,
          facet,
          isTitleOnly: cand.isTitleOnly,
          rankScore: cand.score + (item?.relevanceScore ?? 0)
        });
        if (acceptedTexts.length >= maxPerItem) break;
      }

      if (profile === 'software') {
        const combinedText = normalizeLearning(stripSoftwareQueryEchoPrefix(`${title}。${snippet}`, title, query));
        const combinedFacet = inferSoftwareFacet(`${title} ${snippet}`);
        const combinedContext = `${combinedText} ${title} ${url}`;
        const alreadyHasFacet = candidatePool.some((x) => x.source === url && x.facet === combinedFacet);

        if (
          ['architecture', 'benchmark_cost'].includes(combinedFacet)
          && !alreadyHasFacet
          && combinedText
          && combinedText.length >= 24
          && !isLikelyTruncatedSentence(combinedText)
          && containsAnyToken(combinedContext, subjectTokens.length > 0 ? subjectTokens : anchorTokens)
        ) {
          candidatePool.push({
            text: combinedText,
            source: url,
            domain,
            score: item?.relevanceScore ?? 0,
            facet: combinedFacet,
            isTitleOnly: false,
            rankScore: sentenceScore(`${title} ${snippet}`, tokens) + softwareSignalBonus(`${title} ${snippet}`, url) + (item?.relevanceScore ?? 0) + 3
          });
        }
      }
    }

    const picked = profile === 'software'
      ? selectSoftwareLearnings(candidatePool, Math.min(maxLearnings - learnings.length, 4))
      : candidatePool.slice(0, Math.min(maxLearnings - learnings.length, 4));

    for (const p of picked) {
      const normalizedKey = canonicalDedupKey(p.text);
      if (textSet.has(normalizedKey)) continue;
      textSet.add(normalizedKey);
      learnings.push({
        text: p.text,
        source: p.source,
        domain: p.domain,
        score: p.score
      });
      if (learnings.length >= maxLearnings) break;
    }

    if (learnings.length >= maxLearnings) break;
  }

  return learnings;
}

function getDimensionMap(profile = 'generic') {
  if (profile === 'commodity') {
    return {
      price: ['价格', '基准价', '元/吨', '行情', '区间'],
      futures: ['期货', '主力合约', '基差'],
      supply: ['产能', '产量', '开工率', '供应'],
      demand: ['农业需求', '工业需求', '复合肥', '三聚氰胺', '需求'],
      cost: ['成本', '煤价', '天然气', '利润'],
      policy_trade: ['出口', '配额', '政策', '进出口', '海关']
    };
  }

  if (profile === 'software') {
    return {
      release_version: ['release', '版本', '发布', 'tag', 'changelog', 'latest'],
      ecosystem: ['github', 'repo', 'repository', 'stars', 'forks', 'npm', 'downloads', 'docs', 'release'],
      architecture: ['agent', 'adapter', 'workflow', 'router', 'integration', 'mcp', 'architecture', '架构', 'plugin', 'dashboard', 'security', 'cron', 'ollama', 'sglang', 'vllm'],
      evidence: ['official', 'docs', 'documentation', 'blog', 'research', 'report', 'github', 'npm', 'releases', 'changelog'],
      benchmark_cost: ['benchmark', 'eval', 'latency', 'cost', '性能', '速度', '费用', 'downloads', 'stars', 'forks']
    };
  }

  return {
    factual: ['官方', '研究', '报告', '文档', '博客', '发布', '版本', '数据'],
    ecosystem: ['github', 'docs', 'community', 'repo', 'downloads'],
    implementation: ['workflow', 'integration', 'architecture', 'agent', 'adapter'],
    evaluation: ['benchmark', 'eval', 'latency', 'cost', '性能']
  };
}

function detectCoverage(learnings, profile = 'generic', searchJson = {}) {
  const dm = getDimensionMap(profile);
  const rows = Array.isArray(searchJson?.results) ? searchJson.results : [];
  const supplemental = rows.flatMap((r) => (Array.isArray(r?.results) ? r.results : []).slice(0, 4).map((x) => `${x?.title || ''} ${x?.snippet || ''} ${x?.url || ''}`));
  const text = [...learnings.map((x) => x.text), ...supplemental].join('\n').toLowerCase();
  const coverage = {};
  for (const [k, kws] of Object.entries(dm)) {
    coverage[k] = kws.some((kw) => text.includes(String(kw).toLowerCase()));
  }
  return coverage;
}

function generateFollowUp(searchJson, coverage, question, profile = 'generic') {
  const followUp = [];
  const results = Array.isArray(searchJson?.results) ? searchJson.results : [];

  for (const row of results) {
    const q = row?.query || '';
    const quality = row?.quality || {};
    if ((quality.relevanceRatio ?? 0) < 0.7) {
      if (profile === 'commodity') {
        followUp.push(`${q} 官方 数据 最新 site:gov.cn OR site:stats.gov.cn`);
      } else {
        followUp.push(`${q} official docs OR github OR blog OR report`);
      }
    }
    if ((quality.trustedDomainRatio ?? 0) < 0.5) {
      if (profile === 'commodity') {
        followUp.push(`${q} site:100ppi.com OR site:mysteel.com OR site:eastmoney.com`);
      } else {
        followUp.push(`${q} site:github.com OR site:docs.* OR site:npmjs.com OR site:anthropic.com OR site:nvidia.com`);
      }
    }
  }

  if (profile === 'commodity') {
    if (!coverage.price) followUp.push(`${question} 现货价格 区间 元/吨 最新`);
    if (!coverage.futures) followUp.push(`${question} 主力合约 基差 近30日`);
    if (!coverage.supply) followUp.push(`${question} 产能 产量 开工率 最新`);
    if (!coverage.demand) followUp.push(`${question} 农业需求 工业需求 季节性`);
    if (!coverage.policy_trade) followUp.push(`${question} 出口 配额 海关 数据`);
    if (!coverage.cost) followUp.push(`${question} 成本 煤价 天然气 利润 传导`);
  } else if (profile === 'software') {
    if (!coverage.release_version) followUp.push(`${question} latest release version changelog official`);
    if (!coverage.ecosystem) followUp.push(`${question} github stars forks npm downloads docs`);
    if (!coverage.architecture) followUp.push(`${question} architecture workflow adapter mcp integration`);
    if (!coverage.evidence) followUp.push(`${question} official docs blog report github releases`);
    if (!coverage.benchmark_cost) followUp.push(`${question} benchmark eval latency cost performance`);
  } else {
    if (!coverage.factual) followUp.push(`${question} official report latest data`);
    if (!coverage.ecosystem) followUp.push(`${question} github docs community references`);
    if (!coverage.implementation) followUp.push(`${question} architecture workflow integration details`);
    if (!coverage.evaluation) followUp.push(`${question} benchmark eval performance cost`);
  }

  return [...new Set(followUp)].slice(0, 8);
}

function reflection(mode, learnings, coverage, followUps, profile = 'generic') {
  const dims = Object.values(coverage).filter(Boolean).length;
  const sourceCount = new Set(learnings.map((x) => x.domain).filter(Boolean)).size;

  const minDims = mode === 'quick' ? 2 : mode === 'standard' ? 3 : 5;
  const minLearn = mode === 'quick' ? 4 : mode === 'standard' ? 8 : 12;
  const minSources = mode === 'quick' ? 2 : mode === 'standard' ? 3 : 4;

  const requiredDimsByProfile = {
    commodity: {
      quick: ['price', 'supply'],
      standard: ['price', 'futures', 'supply'],
      deep: ['price', 'futures', 'supply', 'demand', 'policy_trade', 'cost']
    },
    software: {
      quick: ['release_version', 'evidence'],
      standard: ['release_version', 'ecosystem', 'architecture'],
      deep: ['release_version', 'ecosystem', 'architecture', 'evidence', 'benchmark_cost']
    },
    generic: {
      quick: ['factual', 'ecosystem'],
      standard: ['factual', 'ecosystem', 'implementation'],
      deep: ['factual', 'ecosystem', 'implementation', 'evaluation']
    }
  };
  const requiredDimsByMode = requiredDimsByProfile[profile] || requiredDimsByProfile.generic;
  const requiredDims = requiredDimsByMode[mode] || requiredDimsByMode.standard;
  const missingRequired = requiredDims.filter((k) => !coverage[k]);

  const isSufficient = (
    dims >= minDims
    && learnings.length >= minLearn
    && sourceCount >= minSources
    && missingRequired.length === 0
  );

  const knowledgeGap = [];
  for (const [k, v] of Object.entries(coverage)) {
    if (!v) knowledgeGap.push(`缺少${k}维度的有效证据`);
  }
  if (learnings.length < minLearn) knowledgeGap.push(`learnings 数量不足（当前${learnings.length}，目标至少${minLearn}）`);
  if (sourceCount < minSources) knowledgeGap.push(`来源多样性不足（当前${sourceCount}，目标至少${minSources}）`);
  if (missingRequired.length > 0) knowledgeGap.push(`必需维度未覆盖：${missingRequired.join(', ')}`);

  return {
    is_sufficient: isSufficient,
    knowledge_gap: isSufficient ? [] : [...new Set(knowledgeGap)],
    follow_up_queries: isSufficient ? [] : followUps.slice(0, 5)
  };
}

function main() {
  const args = parseArgs(process.argv);
  const searchJson = safeReadJson(args.input);

  const profile = inferResearchProfile(args.question, searchJson);
  const learningsRaw = buildLearnings(searchJson, args.question, args.maxLearnings, profile);
  const coverage = detectCoverage(learningsRaw, profile, searchJson);
  const followUps = generateFollowUp(searchJson, coverage, args.question, profile);
  const reflect = reflection(args.mode, learningsRaw, coverage, followUps, profile);

  const payload = {
    question: args.question,
    mode: args.mode,
    generatedAt: new Date().toISOString(),
    stats: {
      profile,
      learningCount: learningsRaw.length,
      sourceCount: new Set(learningsRaw.map((x) => x.domain).filter(Boolean)).size,
      coverage
    },
    learnings: learningsRaw.map((x) => ({
      text: x.text,
      source: x.source,
      domain: x.domain,
      score: x.score
    })),
    followUpQuestions: followUps,
    sources: [...new Set(learningsRaw.map((x) => x.source))],
    reflection: reflect
  };

  process.stdout.write(JSON.stringify(payload, null, 2));
}

main();
