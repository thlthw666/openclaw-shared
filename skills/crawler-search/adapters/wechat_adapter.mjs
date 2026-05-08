import { runCmdText, safeJsonParse, normalizeItem, clip } from './common.mjs';

const WECHAT_READER = '/root/.openclaw/skills/wechat-reader/main.js';

export async function collectWithWechatAdapter({ url }) {
  const out = runCmdText('node', [WECHAT_READER, 'json', url]);
  const json = safeJsonParse(out, null);
  if (!json || !json.title) throw new Error('wechat-reader returned invalid payload');

  return [
    normalizeItem(
      {
        title: json.title,
        url: json.url || url,
        snippet: clip(json.digest || json.content || ''),
        content: json.content || '',
        metadata: {
          author: json.author || null,
          nickname: json.nickname || null,
          publishTime: json.publishTime || null,
          imageCount: json.imageCount || 0
        }
      },
      'wechat'
    )
  ];
}
