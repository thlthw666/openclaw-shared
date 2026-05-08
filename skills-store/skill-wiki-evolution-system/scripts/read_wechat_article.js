#!/usr/bin/env node
/**
 * 微信公众号文章读取脚本
 * 使用真实浏览器请求头绕过反爬虫机制
 */

const https = require('https');
const url = require('url');

if (process.argv.length < 3) {
  console.error('Usage: node read_wechat_article.js <wechat_article_url>');
  process.exit(1);
}

const articleUrl = process.argv[2];
const parsedUrl = url.parse(articleUrl);

const options = {
  hostname: parsedUrl.hostname,
  path: parsedUrl.path,
  method: 'GET',
  headers: {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://mp.weixin.qq.com/',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1'
  }
};

const req = https.request(options, (res) => {
  let data = '';

  res.on('data', (chunk) => {
    data += chunk;
  });

  res.on('end', () => {
    // 提取文章标题
    const titleMatch = data.match(/<h1[^>]*class="rich_media_title"[^>]*>([^<]+)<\/h1>/);
    const title = titleMatch ? titleMatch[1].trim() : 'Unknown Title';

    // 提取文章内容
    const contentMatch = data.match(/<div[^>]*class="rich_media_content"[^>]*>([\s\S]*?)<\/div>/);
    let content = contentMatch ? contentMatch[1] : '';

    // 清理HTML标签，保留文本
    content = content
      .replace(/<script[^>]*>[\s\S]*?<\/script>/gi, '')
      .replace(/<style[^>]*>[\s\S]*?<\/style>/gi, '')
      .replace(/<[^>]+>/g, '')
      .replace(/&nbsp;/g, ' ')
      .replace(/&lt;/g, '<')
      .replace(/&gt;/g, '>')
      .replace(/&amp;/g, '&')
      .replace(/&quot;/g, '"')
      .replace(/\n\s*\n/g, '\n\n')
      .trim();

    console.log(`# ${title}\n\n${content}`);
  });
});

req.on('error', (e) => {
  console.error(`请求失败: ${e.message}`);
  process.exit(1);
});

req.end();
