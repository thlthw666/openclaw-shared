import { clip, normalizeItem } from './common.mjs';

function decodeXml(text = '') {
  return text
    .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&amp;/g, '&')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .trim();
}

function pickTag(block, tag) {
  const re = new RegExp(`<${tag}[^>]*>([\\s\\S]*?)<\\/${tag}>`, 'i');
  const m = block.match(re);
  return m ? decodeXml(m[1]) : '';
}

function extractRssItems(xml = '', maxResults = 8) {
  const blocks = xml.match(/<item[\s\S]*?<\/item>/gi) || [];
  return blocks.slice(0, maxResults).map((b) => ({
    title: pickTag(b, 'title'),
    url: pickTag(b, 'link'),
    snippet: clip(pickTag(b, 'description') || pickTag(b, 'content:encoded') || ''),
    metadata: {
      pubDate: pickTag(b, 'pubDate') || null,
      guid: pickTag(b, 'guid') || null
    }
  }));
}

function extractAtomEntries(xml = '', maxResults = 8) {
  const blocks = xml.match(/<entry[\s\S]*?<\/entry>/gi) || [];
  return blocks.slice(0, maxResults).map((b) => {
    const linkMatch = b.match(/<link[^>]*href=["']([^"']+)["'][^>]*>/i);
    return {
      title: pickTag(b, 'title'),
      url: linkMatch ? linkMatch[1] : '',
      snippet: clip(pickTag(b, 'summary') || pickTag(b, 'content') || ''),
      metadata: {
        updated: pickTag(b, 'updated') || null,
        id: pickTag(b, 'id') || null
      }
    };
  });
}

export async function collectWithRssAdapter({ url, maxResults = 8, timeoutMs = 15000 }) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const resp = await fetch(url, { signal: controller.signal });
    if (!resp.ok) throw new Error(`RSS HTTP ${resp.status}`);
    const xml = await resp.text();

    const isAtom = /<feed[\s>]/i.test(xml);
    const rows = isAtom ? extractAtomEntries(xml, maxResults) : extractRssItems(xml, maxResults);

    return rows.map((x) => normalizeItem({ ...x, content: '' }, 'rss'));
  } finally {
    clearTimeout(timer);
  }
}
