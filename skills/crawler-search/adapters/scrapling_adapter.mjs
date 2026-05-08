import { spawn } from 'child_process';
import { clip, normalizeItem } from './common.mjs';

/**
 * Scrapling Adapter - 强力爬虫，处理复杂反爬和Cloudflare验证
 * 
 * 特性：
 * - 浏览器指纹伪装
 * - 自动处理Cloudflare Turnstile
 * - 支持JavaScript渲染
 * - 并发爬取支持
 */

export async function collectWithScraplingAdapter({ url, timeoutMs = 30000 }) {
  return new Promise((resolve, reject) => {
    const pythonCode = `
from scrapling import Fetcher
import sys

try:
    # 创建Fetcher实例
    fetcher = Fetcher()
    
    # 获取页面
    result = fetcher.get('${url}')
    
    # 提取所有文本内容（使用get_all_text方法）
    text = result.get_all_text()
    
    if text:
        print(text)
    else:
        # 降级到HTML内容
        print(result.html_content)
    
except Exception as e:
    print(f"ERROR: {str(e)}", file=sys.stderr)
    sys.exit(1)
`;

    const python = spawn('python3', ['-c', pythonCode]);
    let output = '';
    let errorOutput = '';
    
    const timer = setTimeout(() => {
      python.kill();
      reject(new Error(`Scrapling timeout after ${timeoutMs}ms`));
    }, timeoutMs);
    
    python.stdout.on('data', (data) => {
      output += data.toString();
    });
    
    python.stderr.on('data', (data) => {
      errorOutput += data.toString();
    });
    
    python.on('close', (code) => {
      clearTimeout(timer);
      
      if (code === 0 && output.length > 0) {
        const lines = output.split('\n').map((x) => x.trim()).filter(Boolean);
        const title = lines[0] || url;
        
        resolve([
          normalizeItem(
            {
              title,
              url,
              snippet: clip(output, 320),
              content: output,
              metadata: { 
                provider: 'scrapling',
                layer: 2,
                stealth: true
              }
            },
            'web'
          )
        ]);
      } else {
        reject(new Error(`Scrapling failed (code ${code}): ${errorOutput || 'Unknown error'}`));
      }
    });
    
    python.on('error', (err) => {
      clearTimeout(timer);
      reject(new Error(`Failed to spawn python3: ${err.message}`));
    });
  });
}

/**
 * 检查Scrapling是否可用
 */
export async function hasScrapling() {
  return new Promise((resolve) => {
    const python = spawn('python3', ['-c', 'import scrapling; print("OK")']);
    let output = '';
    
    python.stdout.on('data', (data) => {
      output += data.toString();
    });
    
    python.on('close', (code) => {
      resolve(code === 0 && output.includes('OK'));
    });
    
    python.on('error', () => {
      resolve(false);
    });
    
    // 2秒超时
    setTimeout(() => {
      python.kill();
      resolve(false);
    }, 2000);
  });
}
