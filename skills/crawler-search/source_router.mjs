const URL_RE = /^https?:\/\//i;

export function isUrl(text = '') {
  return URL_RE.test((text || '').trim());
}

export function domainOf(raw = '') {
  try {
    return new URL(raw).hostname.toLowerCase();
  } catch {
    return '';
  }
}

function includesAny(text, arr) {
  const lower = (text || '').toLowerCase();
  return arr.some((k) => lower.includes(k));
}

export function detectUrlSource(url = '') {
  const d = domainOf(url);

  if (!d) return 'web';
  if (d.includes('mp.weixin.qq.com')) return 'wechat';
  if (d.includes('youtube.com') || d.includes('youtu.be') || d.includes('bilibili.com') || d.includes('b23.tv')) return 'video';
  if (d.includes('github.com') || d.includes('raw.githubusercontent.com')) return 'github';
  if (d.includes('x.com') || d.includes('twitter.com')) return 'twitter';
  if (d.includes('xiaohongshu.com') || d.includes('xhslink.com')) return 'xiaohongshu';

  if (
    d.includes('rss') ||
    url.endsWith('.xml') ||
    url.includes('/rss') ||
    url.includes('/feed') ||
    url.includes('atom')
  ) {
    return 'rss';
  }

  return 'web';
}

export function detectQuerySource(query = '', opts = {}) {
  const { preferExa = false, preferGrok = false, engine = 'auto' } = opts;
  const q = (query || '').trim();

  // Routing policy:
  // - URL inputs never go to grok adapter
  // - Text inputs may go to grok when:
  //   1) query explicitly asks for Grok/X realtime search
  //   2) caller sets preferGrok=true
  //   3) caller sets engine='grok'
  if (isUrl(q)) return detectUrlSource(q);

  if (engine === 'grok') return 'grok';
  if (preferGrok) return 'grok';
  if (includesAny(q, ['grok', 'x实时', 'twitter实时', 'x search', 'x 搜索', '用grok搜索'])) return 'grok';

  if (includesAny(q, ['twitter', 'x.com', '推特', '时间线'])) return 'twitter';
  if (includesAny(q, ['小红书', 'xiaohongshu'])) return 'xiaohongshu';
  if (includesAny(q, ['rss', 'atom', '订阅'])) return 'rss';
  if (includesAny(q, ['youtube', 'b站', 'bilibili', '字幕'])) return 'video';
  if (includesAny(q, ['github', '仓库', 'issue', 'pr'])) return 'github';

  if (preferExa) return 'exa';
  return 'search';
}
