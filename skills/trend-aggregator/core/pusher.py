#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TrendRadar 智能推送系统
完全复刻TrendRadar的多渠道推送功能

作者: OpenClaw AI
版本: 1.0.0
"""

import asyncio
import json
import logging
import yaml
import aiohttp
import smtplib
from datetime import datetime, time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import sqlite3

# 导入OpenClaw工具
from openclaw_tools import message

logger = logging.getLogger(__name__)

@dataclass
class PushMessage:
    """推送消息数据结构"""
    title: str
    content: str
    content_type: str = "text"  # text/card/markdown/html
    priority: str = "normal"   # low/normal/high/urgent
    channels: List[str] = None
    
    def __post_init__(self):
        if self.channels is None:
            self.channels = ["feishu"]

class SmartPushSystem:
    """智能推送系统"""
    
    def __init__(self, config_path: str = "config/push_settings.yaml"):
        self.config_path = config_path
        self.config = self._load_config()
        self.session = None
        
    def _load_config(self) -> dict:
        """加载推送配置"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"加载推送配置失败: {e}")
            return {}
    
    async def _create_session(self):
        """创建HTTP会话"""
        if self.session is None:
            timeout = aiohttp.ClientTimeout(total=30)
            self.session = aiohttp.ClientSession(timeout=timeout)
    
    async def close(self):
        """关闭会话"""
        if self.session:
            await self.session.close()
    
    def _is_in_time_window(self, channel: str) -> bool:
        """检查是否在推送时间窗口内"""
        channel_config = self.config.get('channels', {}).get(channel, {})
        time_window = channel_config.get('time_window', {})
        
        if not time_window.get('enabled', False):
            return True  # 24小时推送
        
        try:
            now = datetime.now()
            start_time = time.fromisoformat(time_window['start_time'])
            end_time = time.fromisoformat(time_window['end_time'])
            
            current_time = now.time()
            
            if start_time <= end_time:
                return start_time <= current_time <= end_time
            else:  # 跨午夜的情况
                return current_time >= start_time or current_time <= end_time
                
        except Exception as e:
            logger.error(f"时间窗口检查失败: {e}")
            return True  # 出错时允许推送
    
    def _format_message(self, push_message: PushMessage, template_name: str, **kwargs) -> str:
        """格式化消息内容"""
        templates = self.config.get('message_templates', {})
        template = templates.get(template_name, {})
        
        if not template:
            return push_message.content
        
        # 获取格式化配置
        formatting = self.config.get('formatting', {})
        
        # 替换模板变量
        template_content = template.get('template', push_message.content)
        
        # 基础变量
        variables = {
            'date': datetime.now().strftime('%Y-%m-%d'),
            'time': datetime.now().strftime('%H:%M'),
            'title': push_message.title,
            'content': push_message.content,
            'mode': kwargs.get('mode', 'current'),
            'items_count': kwargs.get('items_count', 0),
            'report_link': kwargs.get('report_link', ''),
        }
        
        # 添加特定格式的内容
        if 'top_items' in kwargs:
            variables['top_items'] = kwargs['top_items']
        if 'top_10_items' in kwargs:
            variables['top_10_items'] = kwargs['top_10_items']
        if 'trend_analysis' in kwargs:
            variables['trend_analysis'] = kwargs['trend_analysis']
        if 'keyword_cloud' in kwargs:
            variables['keyword_cloud'] = kwargs['keyword_cloud']
        
        # 格式化内容
        formatted_content = template_content.format(**variables)
        
        return formatted_content
    
    async def send_feishu(self, push_message: PushMessage, **kwargs):
        """发送飞书消息"""
        try:
            channel_config = self.config.get('channels', {}).get('feishu', {})
            
            if not channel_config.get('enabled', False):
                logger.info("飞书推送未启用")
                return False
            
            if not self._is_in_time_window('feishu'):
                logger.info("不在飞书推送时间窗口内")
                return False
            
            webhook_url = channel_config.get('webhook_url')
            if not webhook_url:
                logger.error("飞书webhook URL未配置")
                return False
            
            await self._create_session()
            
            # 根据内容类型生成消息格式
            if push_message.content_type == "card":
                payload = self._create_feishu_card(push_message, **kwargs)
            else:
                payload = self._create_feishu_text(push_message, **kwargs)
            
            # 发送消息
            await self.session.post(webhook_url, json=payload)
            
            logger.info("飞书消息发送成功")
            return True
            
        except Exception as e:
            logger.error(f"飞书消息发送失败: {e}")
            return False
    
    def _create_feishu_card(self, push_message: PushMessage, **kwargs) -> dict:
        """创建飞书卡片消息"""
        template_config = self.config.get('message_templates', {}).get('feishu_card', {})
        
        card_config = template_config.get('card_config', {})
        
        return {
            "msg_type": "interactive",
            "card": {
                "config": {
                    "wide_screen_mode": True
                },
                "header": {
                    "template": card_config.get('color', 'blue'),
                    "title": {
                        "content": push_message.title,
                        "tag": "plain_text"
                    }
                },
                "elements": [
                    {
                        "tag": "div",
                        "text": {
                            "content": push_message.content,
                            "tag": "lark_md"
                        }
                    },
                    {
                        "tag": "action",
                        "actions": [
                            {
                                "tag": "button",
                                "text": {
                                    "content": "查看详情",
                                    "tag": "plain_text"
                                },
                                "type": "primary",
                                "url": kwargs.get('report_link', '')
                            }
                        ]
                    }
                ]
            }
        }
    
    def _create_feishu_text(self, push_message: PushMessage, **kwargs) -> dict:
        """创建飞书文本消息"""
        formatted_content = self._format_message(push_message, 'simple_text', **kwargs)
        
        return {
            "msg_type": "text",
            "content": {
                "text": formatted_content
            }
        }
    
    async def send_dingtalk(self, push_message: PushMessage, **kwargs):
        """发送钉钉消息"""
        try:
            channel_config = self.config.get('channels', {}).get('dingtalk', {})
            
            if not channel_config.get('enabled', False):
                logger.info("钉钉推送未启用")
                return False
            
            if not self._is_in_time_window('dingtalk'):
                logger.info("不在钉钉推送时间窗口内")
                return False
            
            webhook_url = channel_config.get('webhook_url')
            if not webhook_url:
                logger.error("钉钉webhook URL未配置")
                return False
            
            await self._create_session()
            
            # 生成钉钉消息格式
            formatted_content = self._format_message(push_message, 'simple_text', **kwargs)
            
            payload = {
                "msgtype": "text",
                "text": {
                    "content": formatted_content
                }
            }
            
            # 发送消息
            await self.session.post(webhook_url, json=payload)
            
            logger.info("钉钉消息发送成功")
            return True
            
        except Exception as e:
            logger.error(f"钉钉消息发送失败: {e}")
            return False
    
    async def send_telegram(self, push_message: PushMessage, **kwargs):
        """发送Telegram消息"""
        try:
            channel_config = self.config.get('channels', {}).get('telegram', {})
            
            if not channel_config.get('enabled', False):
                logger.info("Telegram推送未启用")
                return False
            
            bot_token = channel_config.get('bot_token')
            chat_id = channel_config.get('chat_id')
            
            if not bot_token or not chat_id:
                logger.error("Telegram配置不完整")
                return False
            
            await self._create_session()
            
            # 格式化消息
            formatted_content = self._format_message(push_message, 'simple_text', **kwargs)
            
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            payload = {
                "chat_id": chat_id,
                "text": formatted_content,
                "parse_mode": "Markdown"
            }
            
            # 发送消息
            await self.session.post(url, json=payload)
            
            logger.info("Telegram消息发送成功")
            return True
            
        except Exception as e:
            logger.error(f"Telegram消息发送失败: {e}")
            return False
    
    async def send_email(self, push_message: PushMessage, **kwargs):
        """发送邮件"""
        try:
            channel_config = self.config.get('channels', {}).get('email', {})
            
            if not channel_config.get('enabled', False):
                logger.info("邮件推送未启用")
                return False
            
            smtp_server = channel_config.get('smtp_server')
            smtp_port = channel_config.get('smtp_port', 587)
            from_email = channel_config.get('from_email')
            password = channel_config.get('password')
            to_emails = channel_config.get('to_emails', [])
            
            if not all([smtp_server, from_email, password, to_emails]):
                logger.error("邮件配置不完整")
                return False
            
            # 格式化邮件内容
            if push_message.content_type == "html":
                html_content = self._format_message(push_message, 'email_html', **kwargs)
                subject = f"🔥 TrendRadar热点报告 - {datetime.now().strftime('%Y-%m-%d')}"
                
                msg = MIMEMultipart('alternative')
                msg['Subject'] = subject
                msg['From'] = from_email
                msg['To'] = ', '.join(to_emails)
                
                html_part = MIMEText(html_content, 'html', 'utf-8')
                msg.attach(html_part)
            else:
                text_content = self._format_message(push_message, 'simple_text', **kwargs)
                subject = "🔥 TrendRadar热点推送"
                
                msg = MIMEText(text_content, 'plain', 'utf-8')
                msg['Subject'] = subject
                msg['From'] = from_email
                msg['To'] = ', '.join(to_emails)
            
            # 发送邮件
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(from_email, password)
            server.send_message(msg)
            server.quit()
            
            logger.info("邮件发送成功")
            return True
            
        except Exception as e:
            logger.error(f"邮件发送失败: {e}")
            return False
    
    async def send_message(self, push_message: PushMessage, **kwargs):
        """发送消息到指定渠道"""
        results = {}
        
        for channel in push_message.channels:
            try:
                if channel == "feishu":
                    results["feishu"] = await self.send_feishu(push_message, **kwargs)
                elif channel == "dingtalk":
                    results["dingtalk"] = await self.send_dingtalk(push_message, **kwargs)
                elif channel == "telegram":
                    results["telegram"] = await self.send_telegram(push_message, **kwargs)
                elif channel == "email":
                    results["email"] = await self.send_email(push_message, **kwargs)
                else:
                    logger.warning(f"不支持推送渠道: {channel}")
                    results[channel] = False
                    
            except Exception as e:
                logger.error(f"发送到{channel}失败: {e}")
                results[channel] = False
        
        return results
    
    async def send_hot_items(self, hot_items: List[dict], mode: str = "current", **kwargs):
        """发送热点项目"""
        if not hot_items:
            return False
        
        # 格式化热点项
        platform_icons = self.config.get('formatting', {}).get('platform_icons', {})
        
        top_10_items = []
        top_50_items = []
        
        for i, item in enumerate(hot_items[:50], 1):
            platform = item.get('platform', '')
            icon = platform_icons.get(platform, '📊')
            title = item.get('title', '')
            score = item.get('score', 0)
            
            formatted_item = f"{i}. {icon} *{title}* - `{score}`"
            
            if i <= 10:
                top_10_items.append(formatted_item)
            top_50_items.append(formatted_item)
        
        # 生成推送消息
        push_message = PushMessage(
            title=f"🔥 TrendRadar热点推送 - {mode}模式",
            content="",
            content_type="text",  # 可以根据需要改为card
            channels=["feishu"]  # 默认飞书
        )
        
        # 发送消息
        results = await self.send_message(
            push_message,
            mode=mode,
            items_count=len(hot_items),
            top_10_items="\n".join(top_10_items),
            top_items="\n".join(top_50_items[:30]),
            **kwargs
        )
        
        return results
    
    async def send_analysis_report(self, analysis_results: dict, **kwargs):
        """发送分析报告"""
        # 格式化分析结果
        report_content = self._format_analysis_report(analysis_results)
        
        push_message = PushMessage(
            title="📊 TrendRadar分析报告",
            content=report_content,
            content_type="card",
            channels=["feishu", "email"]
        )
        
        return await self.send_message(push_message, **kwargs)
    
    def _format_analysis_report(self, analysis_results: dict) -> str:
        """格式化分析报告"""
        content_parts = []
        
        # 基础统计
        if 'platform_stats' in analysis_results:
            stats = analysis_results['platform_stats']
            total_count = sum(s.get('count', 0) for s in stats.values())
            content_parts.append(f"📊 **基础统计**")
            content_parts.append(f"- 总量: {total_count} 条热点")
            
            for platform, stat in stats.items():
                count = stat.get('count', 0)
                avg_score = stat.get('avg_score', 0)
                content_parts.append(f"- {platform}: {count} 条，平均评分 {avg_score}")
        
        # 关键词分析
        if 'top_keywords' in analysis_results:
            keywords = analysis_results['top_keywords'][:10]
            keyword_list = [f"**{kw.get('word', '')}** ({kw.get('weight', 0):.2f})" for kw in keywords]
            content_parts.append(f"\n🏷️ **热门关键词**")
            content_parts.append(", ".join(keyword_list))
        
        # 情感分析
        if 'sentiment_summary' in analysis_results:
            sentiment = analysis_results['sentiment_summary']
            content_parts.append(f"\n💭 **情感分析**")
            content_parts.append(f"- 积极: {sentiment.get('positive', 0)} 条")
            content_parts.append(f"- 消极: {sentiment.get('negative', 0)} 条") 
            content_parts.append(f"- 中性: {sentiment.get('neutral', 0)} 条")
        
        # 趋势分析
        if 'trend_summary' in analysis_results:
            trend = analysis_results['trend_summary']
            content_parts.append(f"\n📈 **趋势分析**")
            content_parts.append(f"- 增长率: {trend.get('growth_rate', 0):.1%}")
            content_parts.append(f"- 稳定性: {trend.get('stability', 0):.1%}")
        
        return "\n".join(content_parts)

# 使用示例
async def main():
    """主函数示例"""
    push_system = SmartPushSystem()
    
    try:
        # 发送测试热点
        test_hot_items = [
            {"title": "示例热点1", "platform": "weibo", "score": 4.5},
            {"title": "示例热点2", "platform": "zhihu", "score": 4.2},
            {"title": "示例热点3", "platform": "baidu_hot", "score": 3.8}
        ]
        
        results = await push_system.send_hot_items(test_hot_items, mode="current")
        print(f"推送结果: {results}")
        
        # 发送分析报告
        test_analysis = {
            "platform_stats": {
                "weibo": {"count": 50, "avg_score": 4.2},
                "zhihu": {"count": 30, "avg_score": 4.0}
            },
            "top_keywords": [
                {"word": "人工智能", "weight": 0.8},
                {"word": "科技", "weight": 0.6}
            ],
            "sentiment_summary": {"positive": 60, "negative": 20, "neutral": 20},
            "trend_summary": {"growth_rate": 0.15, "stability": 0.8}
        }
        
        results = await push_system.send_analysis_report(test_analysis)
        print(f"分析报告推送结果: {results}")
        
    finally:
        await push_system.close()

if __name__ == "__main__":
    asyncio.run(main())