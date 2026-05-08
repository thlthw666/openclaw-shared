#!/usr/bin/env node

/**
 * 微信公众号文章阅读器
 * 支持绕过验证获取文章内容
 */

class WeChatReader {
  constructor() {
    this.userAgent = 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1 MicroMessenger/8.0.42(0x18002a2c) NetType/WIFI Language/zh_CN';
    this.referer = 'https://mp.weixin.qq.com/';
    this.timeout = 15000;
  }

  async readArticle(url) {
    console.log(`🔍 正在读取微信文章: ${url}`);
    
    try {
      // 首先尝试直接访问
      let content = await this.fetchWithRetry(url);
      
      if (!content || content.includes('验证') || content.includes('captcha')) {
        console.log('🔄 检测到验证，尝试其他方法...');
        content = await this.fetchAlternative(url);
      }
      
      if (content) {
        const extracted = this.extractContent(content);
        this.displayContent(extracted, url);
        return extracted;
      } else {
        console.log('❌ 无法获取文章内容');
        return null;
      }
    } catch (error) {
      console.error(`❌ 读取失败: ${error.message}`);
      return null;
    }
  }

  async fetchWithRetry(url, maxRetries = 3) {
    for (let i = 0; i < maxRetries; i++) {
      try {
        const response = await fetch(url, {
          headers: {
            'User-Agent': this.userAgent,
            'Referer': this.referer,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
          },
          timeout: this.timeout
        });
        
        if (response.ok) {
          return await response.text();
        }
      } catch (error) {
        console.log(`🔄 重试 ${i + 1}/${maxRetries}: ${error.message}`);
        if (i === maxRetries - 1) throw error;
        await new Promise(resolve => setTimeout(resolve, 2000));
      }
    }
    return null;
  }

  async fetchAlternative(url) {
    try {
      // 尝试使用weixin格式
      const biz = 'MzI4NDQ1MTg5OA=='; // 示例biz，实际需要从URL获取
      const alternativeUrl = `https://mp.weixin.qq.com/mp/getappmsgext?url=${encodeURIComponent(url)}&__biz=${biz}&mid=2247483634&idx=1&sn=a6f3e0e4f6d8d8d8d8d8d8d8d8d8d8d8`;
      
      const response = await fetch(alternativeUrl, {
        headers: {
          'User-Agent': this.userAgent,
          'Referer': this.referer,
          'Accept': 'application/json, text/plain, */*'
        }
      });
      
      if (response.ok) {
        const data = await response.json();
        return this.parseAppmsgExt(data);
      }
    } catch (error) {
      console.log(`🔄 备用方法失败: ${error.message}`);
    }
    
    return null;
  }

  parseAppmsgExt(data) {
    try {
      if (data && data.app_msg_ext_info) {
        return data.app_msg_ext_info.content || '';
      }
    } catch (error) {
      console.log(`🔄 解析备用数据失败: ${error.message}`);
    }
    return null;
  }

  extractContent(html) {
    if (!html) return null;
    
    // 提取文章标题
    const titleMatch = html.match(/<h1[^>]*>(.*?)<\/h1>/i) || html.match(/<title[^>]*>(.*?)<\/title>/i);
    const title = titleMatch ? titleMatch[1].trim() : '未找到标题';
    
    // 提取文章内容 - 尝试多种选择器
    let content = '';
    
    // 微信文章常见的选择器
    const contentSelectors = [
      /<div[^>]*id="js_content"[^>]*>(.*?)<\/div>/s,
      /<div[^>]*class="rich_media_content"[^>]*>(.*?)<\/div>/s,
      /<section[^>]*class="article-content"[^>]*>(.*?)<\/section>/s,
      /<article[^>]*>(.*?)<\/article>/s
    ];
    
    for (const selector of contentSelectors) {
      const match = html.match(selector);
      if (match && match[1]) {
        content = match[1];
        break;
      }
    }
    
    // 如果没有找到内容，使用通用方法
    if (!content) {
      content = html;
    }
    
    // 清理内容
    content = this.cleanContent(content);
    
    return {
      title: title,
      content: content,
      html: html,
      extracted_at: new Date().toISOString()
    };
  }

  cleanContent(content) {
    return content
      // 移除HTML标签
      .replace(/<[^>]+>/g, '\n')
      // 移除多余的空白
      .replace(/\n\s*\n/g, '\n')
      // 移除特殊字符
      .replace(/&nbsp;/g, ' ')
      .replace(/&quot;/g, '"')
      .replace(/&apos;/g, "'")
      .replace(/&lt;/g, '<')
      .replace(/&gt;/g, '>')
      .replace(/&amp;/g, '&')
      // 移除空行
      .replace(/^\s*[\r\n]/gm, '')
      .trim();
  }

  displayContent(extracted, url) {
    if (!extracted) {
      console.log('❌ 无法显示内容');
      return;
    }
    
    console.log('\n' + '='.repeat(60));
    console.log(`📱 微信文章内容提取`);
    console.log('='.repeat(60));
    console.log(`📰 标题: ${extracted.title}`);
    console.log(`🔗 链接: ${url}`);
    console.log(`⏰ 提取时间: ${extracted.extracted_at}`);
    console.log('-'.repeat(60));
    
    const lines = extracted.content.split('\n');
    console.log(`📝 文章内容 (${lines.length}行):`);
    console.log('-'.repeat(60));
    
    // 显示前200行
    const displayLines = lines.slice(0, Math.min(200, lines.length));
    displayLines.forEach((line, index) => {
      if (line.trim()) {
        console.log(`${(index + 1).toString().padStart(3)}: ${line}`);
      }
    });
    
    if (lines.length > 200) {
      console.log(`\n... 还有 ${lines.length - 200} 行未显示 ...`);
    }
    
    console.log('='.repeat(60));
    
    // 保存到文件
    this.saveContent(extracted, url);
    
    // 尝试添加到知识图谱
    this.addToKnowledgeGraph(extracted, url);
  }

  saveContent(extracted, url) {
    try {
      const fs = require('fs');
      const path = require('path');
      
      const filename = `wechat-article-${Date.now()}.txt`;
      const filepath = path.join('/tmp', filename);
      
      const content = `微信公众号文章提取\n标题: ${extracted.title}\n链接: ${url}\n时间: ${extracted.extracted_at}\n\n${extracted.content}`;
      
      fs.writeFileSync(filepath, content, 'utf8');
      console.log(`💾 内容已保存到: ${filepath}`);
    } catch (error) {
      console.log(`⚠️ 保存文件失败: ${error.message}`);
    }
  }

  addToKnowledgeGraph(extracted, url) {
    try {
      const GraphManager = require('/home/node/.openclaw/workspace/skills/knowledge-graph-mcp/test-graph.js').SimpleGraphManager;
      const manager = new GraphManager();
      
      // 处理文章内容
      manager.processConversation(extracted.content, 'wechat-article');
      
      // 添加URL信息
      const urlEntity = {
        id: `url_${Date.now()}`,
        text: url,
        type: 'url',
        confidence: 1.0,
        metadata: {
          title: extracted.title,
          source: 'wechat',
          extracted_at: extracted.extracted_at
        }
      };
      
      console.log('🧠 文章内容已加入知识图谱');
    } catch (error) {
      console.log(`⚠️ 加入知识图谱失败: ${error.message}`);
    }
  }

  async summaryArticle(url) {
    console.log(`🤖 正在总结微信文章: ${url}`);
    
    const content = await this.readArticle(url);
    
    if (content && content.content) {
      console.log('\n📊 文章总结:');
      console.log('-'.repeat(40));
      
      const paragraphs = content.content.split('\n\n').filter(p => p.trim());
      console.log(`📄 总段落数: ${paragraphs.length}`);
      
      // 提取前几个段落作为摘要
      const summary = paragraphs.slice(0, 5).join('\n\n');
      console.log('\n🎯 核心内容摘要:');
      console.log(summary.substring(0, 1000) + (summary.length > 1000 ? '...' : ''));
      
      // 提取关键词
      const keywords = this.extractKeywords(content.content);
      if (keywords.length > 0) {
        console.log('\n🏷️ 关键词: ' + keywords.join(', '));
      }
      
      console.log('-'.repeat(40));
    }
  }

  extractKeywords(content) {
    const patterns = [
      /\.(。！？)/g,
      /，、；：/g
    ];
    
    const cleaned = content.replace(/[^\u4e00-\u9a5fa-zA-Z0-9\s]/g, ' ').replace(/\s+/g, ' ');
    const words = cleaned.split(/\s+/).filter(word => word.length > 1 && word.length < 10);
    
    // 简单词频统计
    const wordCount = {};
    words.forEach(word => {
      wordCount[word] = (wordCount[word] || 0) + 1;
    });
    
    // 取前10个高频词
    return Object.entries(wordCount)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 10)
      .map(([word, count]) => word);
  }
}

async function main() {
  const reader = new WeChatReader();
  const args = process.argv.slice(2);
  
  if (args.length === 0) {
    console.log(`
📱 微信公众号文章阅读器使用说明:

🎯 基本用法:
  node main.js read <微信文章URL>
  node main.js summary <微信文章URL>

📝 示例:
  node main.js read "https://mp.weixin.qq.com/s/xxxxx"
  node main.js summary "https://mp.weixin.qq.com/s/xxxxx"

🔧 技能命令:
  skill wechat read <微信文章URL>
  skill wechat summary <微信文章URL>
    `);
    return;
  }
  
  const command = args[0];
  const url = args[1];
  
  if (!url) {
    console.log('❌ 请提供微信文章URL');
    return;
  }
  
  switch (command) {
    case 'read':
      await reader.readArticle(url);
      break;
    case 'summary':
      await reader.summaryArticle(url);
      break;
    default:
      console.log(`❌ 未知命令: ${command}`);
  }
}

// 技能调用模式
if (process.argv[2] && process.argv[2] === 'skill') {
  const reader = new WeChatReader();
  const args = process.argv.slice(3);
  
  if (args.length === 0) {
    console.log(`
📱 微信文章阅读器技能命令:

skill wechat read <URL>      # 读取文章内容
skill wechat summary <URL>   # 生成文章总结
skill wechat help           # 显示帮助
    `);
  } else {
    main();
  }
} else {
  main();
}

module.exports = WeChatReader;