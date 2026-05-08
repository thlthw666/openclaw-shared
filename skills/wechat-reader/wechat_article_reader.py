#!/usr/bin/env python3
"""
微信公众号文章读取器 - Python fallback 版本
当 Node.js 版本失败时使用此版本
"""

import sys
import os
import requests
from bs4 import BeautifulSoup
from markdownify import markdownify
from datetime import datetime
import re

class WeChatArticleReader:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        }
        self.timeout = 15
    
    def read_article(self, url):
        """读取微信文章"""
        print(f"🔍 [Python] 正在读取微信文章: {url}")
        
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 提取标题
            title = self.extract_title(soup)
            
            # 提取作者
            author = self.extract_author(soup)
            
            # 提取时间
            publish_time = self.extract_time(soup)
            
            # 提取正文
            content = self.extract_content(soup)
            
            # 转换为 Markdown
            md_content = self.convert_to_markdown(content)
            
            # 构建输出
            result = {
                'title': title,
                'author': author,
                'publish_time': publish_time,
                'content': md_content,
                'url': url,
                'extracted_at': datetime.now().isoformat()
            }
            
            self.display_result(result)
            self.save_to_file(result)
            
            return result
            
        except Exception as e:
            print(f"❌ [Python] 读取失败: {e}")
            return None
    
    def extract_title(self, soup):
        """提取标题"""
        # 尝试多种选择器
        selectors = [
            'h1#activity-name',
            'h1.rich_media_title',
            '.article-title',
            'title'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text().strip()
        
        return '未找到标题'
    
    def extract_author(self, soup):
        """提取作者"""
        selectors = [
            'a.rich_media_meta.rich_media_meta_link',
            '.account_nickname',
            '.weui-desktop-account-info__nickname'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text().strip()
        
        return '未知作者'
    
    def extract_time(self, soup):
        """提取发布时间"""
        selectors = [
            'em#publish_time',
            'span.rich_media_meta.rich_media_meta_text',
            '.publish_time'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text().strip()
        
        return datetime.now().strftime('%Y-%m-%d')
    
    def extract_content(self, soup):
        """提取正文"""
        selectors = [
            'div#js_content',
            'div.rich_media_content',
            'article'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return str(element)
        
        return ''
    
    def convert_to_markdown(self, html_content):
        """HTML 转 Markdown"""
        if not html_content:
            return ''
        
        md = markdownify(
            html_content,
            heading_style="ATX",
            bullets="-",
            links=True
        )
        
        # 清理
        md = re.sub(r'\n{3,}', '\n\n', md)
        md = md.strip()
        
        return md
    
    def display_result(self, result):
        """显示结果"""
        print('\n' + '=' * 60)
        print(f"📱 微信文章内容提取 [Python Fallback]")
        print('=' * 60)
        print(f"📰 标题: {result['title']}")
        print(f"👤 作者: {result['author']}")
        print(f"⏰ 时间: {result['publish_time']}")
        print(f"🔗 链接: {result['url']}")
        print(f"⏱  提取时间: {result['extracted_at']}")
        print('-' * 60)
        
        # 显示前500字
        content_preview = result['content'][:500]
        if len(result['content']) > 500:
            content_preview += '\n\n... (还有 {} 字未显示)'.format(len(result['content']) - 500)
        
        print(f"📝 内容预览:\n{content_preview}")
        print('=' * 60)
    
    def save_to_file(self, result):
        """保存到文件"""
        try:
            import hashlib
            filename = f"wechat-article-{hashlib.md5(result['url'].encode()).hexdigest()[:8]}.md"
            filepath = f"/tmp/{filename}"
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write('---\n')
                f.write(f"title: {result['title']}\n")
                f.write(f"author: {result['author']}\n")
                f.write(f"publish_time: {result['publish_time']}\n")
                f.write(f"source_url: {result['url']}\n")
                f.write(f"extracted_at: {result['extracted_at']}\n")
                f.write('---\n\n')
                f.write(f"# {result['title']}\n\n")
                f.write(f"> 原文链接: {result['url']}\n\n")
                f.write(f"**作者**: {result['author']} | **发布时间**: {result['publish_time']}\n\n")
                f.write('---\n\n')
                f.write(result['content'])
            
            print(f"\n💾 已保存到: {filepath}")
        except Exception as e:
            print(f"\n⚠️ 保存失败: {e}")


def main():
    if len(sys.argv) < 2:
        print("用法: python3 wechat_article_reader.py <微信文章URL>")
        sys.exit(1)
    
    url = sys.argv[1]
    reader = WeChatArticleReader()
    result = reader.read_article(url)
    
    if not result:
        sys.exit(1)


if __name__ == '__main__':
    main()
