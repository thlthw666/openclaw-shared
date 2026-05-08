import { collectWithSearchAdapter } from './search_adapter.mjs';
import { collectWithGrokAdapter } from './grok_adapter.mjs';
import { collectWithWebAdapter } from './web_adapter.mjs';
import { collectWithWechatAdapter } from './wechat_adapter.mjs';
import { collectWithRssAdapter } from './rss_adapter.mjs';
import { collectWithVideoAdapter } from './video_adapter.mjs';
import { collectWithGithubAdapter } from './github_adapter.mjs';
import { collectWithExaAdapter, hasExaKey } from './exa_adapter.mjs';
import { collectWithTwitterAdapter } from './twitter_adapter.mjs';
import { collectWithXiaohongshuAdapter } from './xiaohongshu_adapter.mjs';
import { collectWithScraplingAdapter, hasScrapling } from './scrapling_adapter.mjs';

export const adapters = {
  search: collectWithSearchAdapter,
  grok: collectWithGrokAdapter,
  web: collectWithWebAdapter,
  wechat: collectWithWechatAdapter,
  rss: collectWithRssAdapter,
  video: collectWithVideoAdapter,
  github: collectWithGithubAdapter,
  exa: collectWithExaAdapter,
  twitter: collectWithTwitterAdapter,
  xiaohongshu: collectWithXiaohongshuAdapter,
  scrapling: collectWithScraplingAdapter
};

export function hasAdapter(name) {
  return typeof adapters[name] === 'function';
}

export function getAdapter(name) {
  return adapters[name];
}

export async function runtimeCaps() {
  return {
    exa: hasExaKey(),
    scrapling: await hasScrapling()
  };
}
