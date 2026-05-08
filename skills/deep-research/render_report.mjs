#!/usr/bin/env node
// render_report.mjs
// 输入 extract/search JSON，生成结构化 Markdown 报告

import fs from 'node:fs';

const log = (...args) => console.error('[report]', ...args);

function usageAndExit(msg, code = 1) {
  if (msg) log(msg);
  log('Usage: node render_report.mjs --extract <extract.json> [--search <search.json>] [--out <report.md>]');
  process.exit(code);
}

function parseArgs(argv) {
  const args = { extract: '', search: '', out: '' };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];
    if (k === '--extract') {
      args.extract = v; i++;
    } else if (k === '--search') {
      args.search = v; i++;
    } else if (k === '--out') {
      args.out = v; i++;
    } else if (k === '--help' || k === '-h') {
      usageAndExit('', 0);
    } else {
      usageAndExit(`Unknown arg: ${k}`);
    }
  }
  if (!args.extract) usageAndExit('ERROR: --extract is required');
  return args;
}

function readJson(p) {
  return JSON.parse(fs.readFileSync(p, 'utf8'));
}

function domainOf(url = '') {
  try { return new URL(url).hostname.toLowerCase(); } catch { return ''; }
}

function coverBadge(v) {
  return v ? '✅' : '❌';
}

function coverageLines(profile = 'generic', coverage = {}) {
  const maps = {
    commodity: ['price', 'futures', 'supply', 'demand', 'policy_trade', 'cost'],
    software: ['release_version', 'ecosystem', 'architecture', 'evidence', 'benchmark_cost'],
    generic: ['factual', 'ecosystem', 'implementation', 'evaluation']
  };
  const keys = maps[profile] || maps.generic;
  return keys.map((k) => `- ${k}: ${coverBadge(coverage[k])}`).join('\n');
}

function buildMarkdown(extractJson, searchJson) {
  const q = extractJson.question || '（未提供问题）';
  const stats = extractJson.stats || {};
  const profile = stats.profile || 'generic';
  const coverage = stats.coverage || {};
  const reflection = extractJson.reflection || {};
  const learnings = Array.isArray(extractJson.learnings) ? extractJson.learnings : [];
  const follow = Array.isArray(extractJson.followUpQuestions) ? extractJson.followUpQuestions : [];

  const sources = [...new Set(learnings.map((x) => x.source).filter(Boolean))];
  const topDomains = {};
  for (const s of sources) {
    const d = domainOf(s);
    if (!d) continue;
    topDomains[d] = (topDomains[d] || 0) + 1;
  }

  let searchQuality = '';
  if (searchJson && Array.isArray(searchJson.results)) {
    const lines = searchJson.results.map((r) => {
      const qy = r.query || '';
      const qu = r.quality || {};
      return `- ${qy}\n  - relevanceRatio: ${qu.relevanceRatio ?? 'NA'} | trustedDomainRatio: ${qu.trustedDomainRatio ?? 'NA'} | maxDomainRatio: ${qu.maxDomainRatio ?? 'NA'}`;
    });
    searchQuality = lines.join('\n');
  }

  const keyLearn = learnings.slice(0, 12).map((x) => `- ${x.text}  \n  Source: ${x.source}`).join('\n');
  const sourceLines = sources.map((s) => `- ${s}`).join('\n');
  const followLines = (reflection.is_sufficient ? [] : (reflection.follow_up_queries || follow)).map((x) => `- ${x}`).join('\n');

  return `# 深度研究报告\n\n## 研究问题\n${q}\n\n## 结论状态\n- 充分性（is_sufficient）：**${reflection.is_sufficient ? '是' : '否'}**\n- profile：${profile}\n- learnings 数量：${stats.learningCount ?? learnings.length}\n- 来源域名数：${stats.sourceCount ?? Object.keys(topDomains).length}\n\n## 维度覆盖\n${coverageLines(profile, coverage)}\n\n## 关键发现\n${keyLearn || '- （无）'}\n\n${searchQuality ? `## 检索质量\n${searchQuality}\n\n` : ''}## 后续补充查询\n${followLines || '- 无'}\n\n## 全部来源\n${sourceLines || '- （无）'}\n`;
}

function main() {
  const args = parseArgs(process.argv);
  const extractJson = readJson(args.extract);
  const searchJson = args.search ? readJson(args.search) : null;

  const md = buildMarkdown(extractJson, searchJson);
  if (args.out) {
    fs.writeFileSync(args.out, md, 'utf8');
    process.stdout.write(args.out);
  } else {
    process.stdout.write(md);
  }
}

main();
