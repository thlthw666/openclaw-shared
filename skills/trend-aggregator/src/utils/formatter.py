#!/usr/bin/env python3
"""
Push Content Formatter - 推送内容格式化工具

根据不同的推送类型和目标渠道，生成不同格式的推送内容。
支持多种格式：Markdown、HTML、纯文本等。
"""

from datetime import datetime
from typing import List, Dict, Any
from ..models.trend_item import TrendItem


class PushFormatter:
    """推送内容格式化器"""
    
    def __init__(self):
        """初始化格式化器"""
        self.platform_emojis = {
            'weibo': '📱',
            'zhihu': '💭',
            'baidu': '🔍',
            'toutiao': '📰',
            'douyin': '🎵',
            'bilibili': '📺',
            'tieba': '💬',
            'pengpai': '⚡',
            'fenghuang': '🔥',
            'wallstreet': '💹',
            'cailian': '📊',
            'sina': '🌐',
            '163': '📧',
            'qq': '🐧',
            'sohu': '🦊',
            'ifeng': '📺',
            '36kr': '💡',
            'ithome': '💻',
            'weixin': '💬',
            'autohome': '🚗',
            'smzdm': '💰',
            'douban': '📚',
            'tieba': '💬',
            'csdn': '👨‍💻',
            'github': '🐙',
            'v2ex': '🌍',
            'producthunt': '🚀',
            'reddit': '🤖',
            'hackernews': '💻',
            'twitter': '🐦',
            'linkedin': '💼',
            'medium': '📝',
            'youtube': '📺',
            'tiktok': '🎵',
            'instagram': '📷'
        }
    
    def format_push_content(self, push_type: str, items: List[TrendItem], 
                          format_type: str = 'markdown') -> str:
        """
        格式化推送内容
        
        Args:
            push_type: 推送类型 (daily/current/incremental)
            items: 趋势项目列表
            format_type: 格式类型 (markdown/html/text)
            
        Returns:
            str: 格式化的内容
        """
        if format_type == 'markdown':
            return self._format_markdown(push_type, items)
        elif format_type == 'html':
            return self._format_html(push_type, items)
        elif format_type == 'text':
            return self._format_text(push_type, items)
        else:
            return self._format_markdown(push_type, items)
    
    def _format_markdown(self, push_type: str, items: List[TrendItem]) -> str:
        """
        格式化为Markdown格式
        
        Args:
            push_type: 推送类型
            items: 趋势项目列表
            
        Returns:
            str: Markdown格式内容
        """
        lines = []
        
        # 根据推送类型添加不同的头部
        if push_type == 'daily':
            lines.append("# 📊 热点日报")
            lines.append("")
            lines.append(f"**时间**: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}")
            lines.append(f"**条数**: {len(items)}条精选热点")
            lines.append("")
            lines.append("---")
            lines.append("")
            
        elif push_type == 'current':
            lines.append("# 🔥 实时热点")
            lines.append("")
            lines.append(f"**时间**: {datetime.now().strftime('%Y%m%d %H:%M')}")
            lines.append(f"**条数**: {len(items)}条最新热点")
            lines.append("")
            lines.append("---")
            lines.append("")
            
        elif push_type == 'incremental':
            lines.append("# ⚡ 新增热点")
            lines.append("")
            lines.append(f"**时间**: {datetime.now().strftime('%H:%M')}")
            lines.append(f"**条数**: {len(items)}条新发现")
            lines.append("")
            lines.append("---")
            lines.append("")
        
        # 添加热点内容
        for i, item in enumerate(items, 1):
            platform_emoji = self.platform_emojis.get(item.platform.lower(), '📰')
            
            # 标题行
            lines.append(f"## {i}. {platform_emoji} {item.title}")
            
            # 基本信息
            lines.append("")
            info_line = f"**平台**: {item.platform} | **热度**: {item.rank_score:.1f}"
            
            if item.publish_time:
                time_str = item.publish_time.strftime('%H:%M')
                info_line += f" | **时间**: {time_str}"
            
            if item.trend_type:
                info_line += f" | **类型**: {item.trend_type.value}"
            
            lines.append(info_line)
            
            # 摘要
            if item.summary:
                lines.append("")
                lines.append(f"📝 {item.summary}")
            
            # 相关标签
            if item.keywords:
                keywords_str = " ".join([f"#{kw}" for kw in item.keywords[:5]])
                lines.append("")
                lines.append(f"🏷️ {keywords_str}")
            
            # 链接
            if item.url:
                lines.append("")
                lines.append(f"🔗 [查看原文]({item.url})")
            
            # 分隔线
            lines.append("")
            lines.append("---")
            lines.append("")
        
        # 添加尾部信息
        lines.append("📡 *由 TrendRadar 智能推送*")
        lines.append("")
        lines.append("_想了解更多热点详情，请在 TrendRadar 中查询_")
        
        return "\n".join(lines)
    
    def _format_html(self, push_type: str, items: List[TrendItem]) -> str:
        """
        格式化为HTML格式
        
        Args:
            push_type: 推送类型
            items: 趋势项目列表
            
        Returns:
            str: HTML格式内容
        """
        html_lines = ['<!DOCTYPE html>', '<html>', '<head>', '<meta charset="UTF-8">']
        
        # 根据推送类型设置标题
        if push_type == 'daily':
            html_lines.append('<title>热点日报</title>')
        elif push_type == 'current':
            html_lines.append('<title>实时热点</title>')
        elif push_type == 'incremental':
            html_lines.append('<title>新增热点</title>')
        
        html_lines.extend([
            '<style>',
            'body { font-family: Arial, sans-serif; margin: 20px; line-height: 1.6; }',
            '.header { background: #f5f5f5; padding: 15px; border-radius: 5px; margin-bottom: 20px; }',
            '.item { border-left: 4px solid #2196F3; padding-left: 15px; margin-bottom: 20px; }',
            '.title { font-weight: bold; font-size: 16px; margin-bottom: 5px; }',
            '.info { color: #666; font-size: 12px; margin-bottom: 10px; }',
            '.summary { margin-bottom: 10px; }',
            '.keywords { color: #0366d6; margin-bottom: 10px; }',
            '.link { color: #2196F3; text-decoration: none; }',
            '.footer { text-align: center; color: #999; margin-top: 30px; font-size: 12px; }',
            '</style>',
            '</head>',
            '<body>'
        ])
        
        # 头部信息
        title_text = {
            'daily': '📊 热点日报',
            'current': '🔥 实时热点',
            'incremental': '⚡ 新增热点'
        }.get(push_type, '📰 热点推送')
        
        html_lines.append(f'<div class="header">')
        html_lines.append(f'<h1>{title_text}</h1>')
        html_lines.append(f'<p>时间: {datetime.now().strftime("%Y年%m月%d日 %H:%M")} | 条数: {len(items)}条</p>')
        html_lines.append('</div>')
        
        # 热点内容
        for i, item in enumerate(items, 1):
            platform_emoji = self.platform_emojis.get(item.platform.lower(), '📰')
            
            html_lines.append('<div class="item">')
            html_lines.append(f'<div class="title">{i}. {platform_emoji} {item.title}</div>')
            
            # 基本信息
            info_items = [f"平台: {item.platform}", f"热度: {item.rank_score:.1f}"]
            if item.publish_time:
                info_items.append(f"时间: {item.publish_time.strftime('%H:%M')}")
            if item.trend_type:
                info_items.append(f"类型: {item.trend_type.value}")
            
            html_lines.append(f'<div class="info">{" | ".join(info_items)}</div>')
            
            # 摘要
            if item.summary:
                html_lines.append(f'<div class="summary">📝 {item.summary}</div>')
            
            # 关键词
            if item.keywords:
                keywords_html = " ".join([f'<span class="keyword">#{kw}</span>' for kw in item.keywords[:5]])
                html_lines.append(f'<div class="keywords">🏷️ {keywords_html}</div>')
            
            # 链接
            if item.url:
                html_lines.append(f'<div class="link"><a href="{item.url}" target="_blank">🔗 查看原文</a></div>')
            
            html_lines.append('</div>')
        
        # 尾部
        html_lines.extend([
            '<div class="footer">',
            '📡 由 TrendRadar 智能推送<br>',
            '想了解更多热点详情，请在 TrendRadar 中查询',
            '</div>',
            '</body>',
            '</html>'
        ])
        
        return "\n".join(html_lines)
    
    def _format_text(self, push_type: str, items: List[TrendItem]) -> str:
        """
        格式化为纯文本格式
        
        Args:
            push_type: 推送类型
            items: 趋势项目列表
            
        Returns:
            str: 纯文本格式内容
        """
        lines = []
        
        # 头部
        if push_type == 'daily':
            lines.append("【热点日报】")
        elif push_type == 'current':
            lines.append("【实时热点】")
        elif push_type == 'incremental':
            lines.append("【新增热点】")
        
        lines.append(f"时间: {datetime.now().strftime('%Y%m%d %H:%M')} | 条数: {len(items)}条")
        lines.append("=" * 50)
        lines.append("")
        
        # 热点内容
        for i, item in enumerate(items, 1):
            platform_emoji = self.platform_emojis.get(item.platform.lower(), '📰')
            lines.append(f"{i}. {platform_emoji} {item.title}")
            
            info_line = f"   平台: {item.platform} | 热度: {item.rank_score:.1f}"
            if item.publish_time:
                info_line += f" | 时间: {item.publish_time.strftime('%H:%M')}"
            lines.append(info_line)
            
            if item.summary:
                lines.append(f"   摘要: {item.summary}")
            
            if item.keywords:
                keywords_str = " ".join([f"#{kw}" for kw in item.keywords[:5]])
                lines.append(f"   标签: {keywords_str}")
            
            if item.url:
                lines.append(f"   链接: {item.url}")
            
            lines.append("")
            lines.append("-" * 30)
            lines.append("")
        
        # 尾部
        lines.append("📡 由 TrendRadar 智能推送")
        lines.append("想了解更多热点详情，请在 TrendRadar 中查询")
        
        return "\n".join(lines)
    
    def format_feishu_card(self, push_type: str, items: List[TrendItem]) -> Dict[str, Any]:
        """
        格式化为飞书卡片格式
        
        Args:
            push_type: 推送类型
            items: 趋势项目列表
            
        Returns:
            Dict: 飞书卡片配置
        """
        # 限制卡片中显示的项目数量
        display_items = items[:10]
        
        card_config = {
            "config": {
                "wide_screen_mode": True
            },
            "header": {
                "title": {
                    "content": {
                        "tag": "plain_text",
                        "text": "热点推送" if push_type == "daily" else 
                                "实时热点" if push_type == "current" else "新增热点"
                    },
                    "tag": "lark_md"
                },
                "template": self._get_feishu_color(push_type)
            },
            "elements": []
        }
        
        # 添加摘要信息
        summary_text = f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M')} | 条数: {len(items)}条"
        card_config["elements"].append({
            "tag": "div",
            "text": {
                "content": summary_text,
                "tag": "plain_text"
            }
        })
        
        # 添加每个热点项目
        for i, item in enumerate(display_items, 1):
            platform_emoji = self.platform_emojis.get(item.platform.lower(), '📰')
            
            # 标题
            title_content = f"{i}. {platform_emoji} **{item.title}**"
            
            # 详情
            detail_lines = [f"平台: {item.platform} | 热度: {item.rank_score:.1f}"]
            if item.publish_time:
                detail_lines.append(f"时间: {item.publish_time.strftime('%H:%M')}")
            if item.summary:
                detail_lines.append(f"摘要: {item.summary}")
            
            detail_text = "\n".join(detail_lines)
            
            # 添加到卡片
            card_config["elements"].extend([
                {
                    "tag": "div",
                    "text": {
                        "content": title_content,
                        "tag": "lark_md"
                    }
                },
                {
                    "tag": "div",
                    "text": {
                        "content": detail_text,
                        "tag": "lark_md"
                    }
                },
                {
                    "tag": "hr"
                } if i < len(display_items) else None
            ])
        
        # 移除最后的分隔线
        if card_config["elements"] and card_config["elements"][-1] == {"tag": "hr"}:
            card_config["elements"].pop()
        
        # 添加尾部信息
        if len(items) > 10:
            card_config["elements"].append({
                "tag": "div",
                "text": {
                    "content": f"... 还有 {len(items) - 10} 条热点",
                    "tag": "plain_text"
                }
            })
        
        card_config["elements"].append({
            "tag": "div",
            "text": {
                "content": "📡 由 TrendRadar 智能推送",
                "tag": "plain_text"
            }
        })
        
        return card_config
    
    def _get_feishu_color(self, push_type: str) -> str:
        """
        获取飞书主题颜色
        
        Args:
            push_type: 推送类型
            
        Returns:
            str: 颜色模板名称
        """
        color_map = {
            'daily': 'grey',
            'current': 'red',
            'incremental': 'blue'
        }
        return color_map.get(push_type, 'grey')
    
    def format_telegram_message(self, push_type: str, items: List[TrendItem]) -> str:
        """
        格式化为Telegram消息格式
        
        Args:
            push_type: 推送类型
            items: 趋势项目列表
            
        Returns:
            str: Telegram消息格式
        """
        # Telegram消息格式限制
        max_items = 20
        display_items = items[:max_items]
        
        emoji_map = {
            'daily': '📊',
            'current': '🔥', 
            'incremental': '⚡'
        }
        
        lines = [f"{emoji_map.get(push_type, '📰')} *热点推送*"]
        lines.append(f"🕐 `{datetime.now().strftime('%Y-%m-%d %H:%M')}` | 📊 `{len(items)}条`")
        lines.append("")
        
        for i, item in enumerate(display_items, 1):
            platform_emoji = self.platform_emojis.get(item.platform.lower(), '📰')
            lines.append(f"{i}. {platform_emoji} *{item.title}*")
            
            # 基本信息
            info_lines = [f"📱 {item.platform}", f"🔥 {item.rank_score:.1f}"]
            if item.publish_time:
                info_lines.append(f"⏰ {item.publish_time.strftime('%H:%M')}")
            
            lines.append(" | ".join(info_lines))
            
            # 摘要
            if item.summary:
                lines.append(f"📝 {item.summary}")
            
            lines.append("")
        
        if len(items) > max_items:
            lines.append(f"... 还有 {len(items) - max_items} 条热点")
        
        lines.append("")
        lines.append("📡 _由 TrendRadar 智能推送_")
        
        return "\n".join(lines)
    
    def format_dingtalk_message(self, push_type: str, items: List[TrendItem]) -> Dict[str, Any]:
        """
        格式化为钉钉消息格式
        
        Args:
            push_type: 推送类型
            items: 趋势项目列表
            
        Returns:
            Dict: 钉钉消息配置
        """
        title_map = {
            'daily': '热点日报',
            'current': '实时热点',
            'incremental': '新增热点'
        }
        
        # 生成Markdown内容
        markdown_content = self._format_markdown(push_type, items[:15])  # 限制条数
        
        return {
            "msgtype": "markdown",
            "markdown": {
                "title": title_map.get(push_type, '热点推送'),
                "text": markdown_content
            }
        }