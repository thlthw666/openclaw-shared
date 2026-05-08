import { clip, normalizeItem } from './common.mjs';
import { collectWithScraplingAdapter, hasScrapling } from './scrapling_adapter.mjs';

function toJinaReaderUrl(url) {
  const clean = String(url || '').trim();
  return `https://r.jina.ai/http://${clean.replace(/^https?:\/\//i, '')}`;
}

function toMarkdownNewUrl(url) {
  const clean = String(url || '').trim();
  return `https://markdown.new/${clean}`;
}

// 缓存Scrapling可用性检查结果
let scraplingAvailable = null;

async function checkScraplingAvailable() {
  if (scraplingAvailable === null) {
    scraplingAvailable = await hasScrapling();
    console.log(`[web_adapter] Scrapling available: ${scraplingAvailable}`);
  }
  return scraplingAvailable;
}

/**
 * 三层智能爬取策略
 * Layer 1: markdown.new/ (最快，适合cloudflare保护的网站)
 * Layer 2: Scrapling (强力，处理复杂反爬，浏览器指纹伪装)
 * Layer 3: Jina Reader (稳定备用)
 */
export async function collectWithWebAdapter({ url, timeoutMs = 15000 }) {
  const errors = [];
  
  // Layer 1: Try markdown.new/ first (fastest, works with cloudflare)
  try {
    console.log(`[web_adapter] Layer 1: Trying markdown.new/ for ${url}`);
    const markdownUrl = toMarkdownNewUrl(url);
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 8000); // 8s timeout for markdown.new
    
    try {
      const resp = await fetch(markdownUrl, { signal: controller.signal });
      if (resp.ok) {
        const text = await resp.text();
        // Check if we got actual content (not error page)
        if (text.length > 100 && !text.includes('404') && !text.includes('error')) {
          const lines = text.split('\n').map((x) => x.trim()).filter(Boolean);
          const title = lines[0] || url;
          
          console.log(`[web_adapter] ✅ Layer 1 success: markdown.new/ (${text.length} chars)`);
          return [
            normalizeItem(
              {
                title,
                url,
                snippet: clip(text, 320),
                content: text,
                metadata: { provider: 'markdown.new', layer: 1 }
              },
              'web'
            )
          ];
        }
      }
    } finally {
      clearTimeout(timer);
    }
  } catch (e) {
    errors.push(`markdown.new: ${e.message}`);
    console.log(`[web_adapter] Layer 1 failed: ${e.message}`);
  }
  
  // Layer 2: Try Scrapling (if available)
  if (await checkScraplingAvailable()) {
    try {
      console.log(`[web_adapter] Layer 2: Trying Scrapling for ${url}`);
      const result = await collectWithScraplingAdapter({ url, timeoutMs: 25000 });
      console.log(`[web_adapter] ✅ Layer 2 success: Scrapling (${result[0].content.length} chars)`);
      return result;
    } catch (e) {
      errors.push(`scrapling: ${e.message}`);
      console.log(`[web_adapter] Layer 2 failed: ${e.message}`);
    }
  } else {
    console.log(`[web_adapter] Layer 2 skipped: Scrapling not available`);
  }
  
  // Layer 3: Fallback to Jina Reader (existing stable solution)
  try {
    console.log(`[web_adapter] Layer 3: Trying Jina Reader for ${url}`);
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    
    try {
      const readerUrl = toJinaReaderUrl(url);
      const resp = await fetch(readerUrl, { signal: controller.signal });
      if (!resp.ok) throw new Error(`Jina Reader HTTP ${resp.status}`);

      const text = await resp.text();
      const lines = text.split('\n').map((x) => x.trim()).filter(Boolean);
      const title = (lines.find((x) => x.toLowerCase().startsWith('title:')) || '').replace(/^title:\s*/i, '') || url;

      console.log(`[web_adapter] ✅ Layer 3 success: Jina Reader (${text.length} chars)`);
      return [
        normalizeItem(
          {
            title,
            url,
            snippet: clip(text, 320),
            content: text,
            metadata: { provider: 'jina-reader', layer: 3 }
          },
          'web'
        )
      ];
    } finally {
      clearTimeout(timer);
    }
  } catch (e) {
    errors.push(`jina-reader: ${e.message}`);
    console.log(`[web_adapter] Layer 3 failed: ${e.message}`);
  }
  
  // All layers failed
  throw new Error(`All web adapters failed for ${url}. Errors: ${errors.join('; ')}`);
}
