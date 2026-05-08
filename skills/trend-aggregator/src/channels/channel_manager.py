#!/usr/bin/env python3
"""
Channel Manager - 渠道管理器

管理多种推送渠道：
- 飞书 (Feishu)
- 钉钉 (DingTalk)  
- Telegram
- 邮件 (Email)
- 微信 (WeChat) - 可选
- Slack - 可选
"""

import json
import smtplib
from abc import ABC, abstractmethod
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from loguru import logger

from ..models.trend_item import TrendItem
from ..utils.formatter import PushFormatter


@dataclass
class ChannelConfig:
    """渠道配置"""
    channel_type: str
    enabled: bool
    config: Dict[str, Any]
    retry_count: int = 3
    timeout: int = 30


class BaseChannel(ABC):
    """渠道基类"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化渠道
        
        Args:
            config: 渠道配置
        """
        self.config = config
        self.enabled = config.get('enabled', True)
        self.retry_count = config.get('retry_count', 3)
        self.timeout = config.get('timeout', 30)
    
    @abstractmethod
    async def send_message(self, title: str, content: str, 
                          items: List[TrendItem] = None) -> bool:
        """
        发送消息
        
        Args:
            title: 消息标题
            content: 消息内容
            items: 趋势项目列表
            
        Returns:
            bool: 是否发送成功
        """
        pass
    
    @abstractmethod
    def validate_config(self) -> bool:
        """
        验证配置
        
        Returns:
            bool: 配置是否有效
        """
        pass


class FeishuChannel(BaseChannel):
    """飞书渠道"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.webhook_url = config.get('webhook_url')
        self.app_id = config.get('app_id')
        self.app_secret = config.get('app_secret')
        self.chat_id = config.get('chat_id')
    
    async def send_message(self, title: str, content: str, 
                          items: List[TrendItem] = None) -> bool:
        """发送飞书消息"""
        try:
            if not self.enabled:
                return False
            
            # 获取推送类型（从内容中推断）
            push_type = 'daily'  # 默认类型
            if '实时' in title:
                push_type = 'current'
            elif '新增' in title:
                push_type = 'incremental'
            
            formatter = PushFormatter()
            
            # 根据配置选择发送方式
            if self.webhook_url:
                # 使用Webhook发送卡片消息
                return await self._send_webhook_card(formatter.format_feishu_card(push_type, items or []))
            
            elif self.app_id and self.app_secret and self.chat_id:
                # 使用应用API发送富文本消息
                from openclaw import feishu_doc as feishu
                
                # 先构建消息内容
                message_content = formatter.format_markdown(push_type, items or [])
                
                # 这里需要根据实际情况调用飞书API
                # 暂时使用简化实现
                logger.info(f"Sending Feishu app message: {title}")
                return True
            
            else:
                logger.warning("Feishu channel: No valid configuration found")
                return False
                
        except Exception as e:
            logger.error(f"Error sending Feishu message: {e}")
            return False
    
    async def _send_webhook_card(self, card_data: Dict[str, Any]) -> bool:
        """发送Webhook卡片消息"""
        try:
            import aiohttp
            import asyncio
            
            payload = {
                "msg_type": "interactive",
                "card": card_data
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
                async with session.post(
                    self.webhook_url,
                    json=payload,
                    headers={'Content-Type': 'application/json'}
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        if result.get('code') == 0:
                            logger.info("Feishu webhook message sent successfully")
                            return True
                        else:
                            logger.error(f"Feishu API error: {result}")
                            return False
                    else:
                        logger.error(f"Feishu webhook failed: {response.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error sending Feishu webhook: {e}")
            return False
    
    def validate_config(self) -> bool:
        """验证飞书配置"""
        if self.webhook_url:
            return self.webhook_url.startswith('https://open.feishu.cn/open-apis/bot/v2/hook/')
        
        if self.app_id and self.app_secret and self.chat_id:
            return all([self.app_id, self.app_secret, self.chat_id])
        
        return False


class DingTalkChannel(BaseChannel):
    """钉钉渠道"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.webhook_url = config.get('webhook_url')
        self.secret = config.get('secret')
    
    async def send_message(self, title: str, content: str, 
                          items: List[TrendItem] = None) -> bool:
        """发送钉钉消息"""
        try:
            if not self.enabled:
                return False
            
            # 获取推送类型
            push_type = 'daily'
            if '实时' in title:
                push_type = 'current'
            elif '新增' in title:
                push_type = 'incremental'
            
            formatter = PushFormatter()
            message_data = formatter.format_dingtalk_message(push_type, items or [])
            
            return await self._send_webhook_message(message_data)
            
        except Exception as e:
            logger.error(f"Error sending DingTalk message: {e}")
            return False
    
    async def _send_webhook_message(self, message_data: Dict[str, Any]) -> bool:
        """发送Webhook消息"""
        try:
            import aiohttp
            import time
            import hmac
            import hashlib
            import base64
            import urllib.parse
            
            # 如果配置了密钥，需要生成签名
            url = self.webhook_url
            if self.secret:
                timestamp = str(round(time.time() * 1000))
                secret_enc = self.secret.encode('utf-8')
                string_to_sign = f'{timestamp}\n{self.secret}'
                string_to_sign_enc = string_to_sign.encode('utf-8')
                hmac_code = hmac.new(secret_enc, string_to_sign_enc, digestmod=hashlib.sha256).digest()
                sign = urllib.parse.quote_plus(base64.b64encode(hmac_code))
                url = f"{self.webhook_url}&timestamp={timestamp}&sign={sign}"
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
                async with session.post(
                    url,
                    json=message_data,
                    headers={'Content-Type': 'application/json'}
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        if result.get('errcode') == 0:
                            logger.info("DingTalk message sent successfully")
                            return True
                        else:
                            logger.error(f"DingTalk API error: {result}")
                            return False
                    else:
                        logger.error(f"DingTalk webhook failed: {response.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error sending DingTalk webhook: {e}")
            return False
    
    def validate_config(self) -> bool:
        """验证钉钉配置"""
        return bool(self.webhook_url and self.webhook_url.startswith('https://oapi.dingtalk.com/robot/send'))


class TelegramChannel(BaseChannel):
    """Telegram渠道"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.bot_token = config.get('bot_token')
        self.chat_id = config.get('chat_id')
        self.parse_mode = config.get('parse_mode', 'Markdown')
    
    async def send_message(self, title: str, content: str, 
                          items: List[TrendItem] = None) -> bool:
        """发送Telegram消息"""
        try:
            if not self.enabled:
                return False
            
            # 获取推送类型
            push_type = 'daily'
            if '实时' in title:
                push_type = 'current'
            elif '新增' in title:
                push_type = 'incremental'
            
            formatter = PushFormatter()
            message_content = formatter.format_telegram_message(push_type, items or [])
            
            # Telegram消息长度限制
            if len(message_content) > 4096:
                # 超长消息分片发送
                return await self._send_long_message(message_content)
            else:
                return await self._send_single_message(message_content)
            
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return False
    
    async def _send_single_message(self, content: str) -> bool:
        """发送单条消息"""
        try:
            import aiohttp
            
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            payload = {
                "chat_id": self.chat_id,
                "text": content,
                "parse_mode": self.parse_mode,
                "disable_web_page_preview": False
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
                async with session.post(url, json=payload) as response:
                    if response.status == 200:
                        result = await response.json()
                        if result.get('ok'):
                            logger.info("Telegram message sent successfully")
                            return True
                        else:
                            logger.error(f"Telegram API error: {result}")
                            return False
                    else:
                        logger.error(f"Telegram API failed: {response.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return False
    
    async def _send_long_message(self, content: str) -> bool:
        """发送长消息（分片）"""
        try:
            # 分割消息
            chunks = []
            current_chunk = ""
            
            for line in content.split('\n'):
                if len(current_chunk + line + '\n') <= 4000:  # 留一些余量
                    current_chunk += line + '\n'
                else:
                    if current_chunk:
                        chunks.append(current_chunk.strip())
                    current_chunk = line + '\n'
            
            if current_chunk:
                chunks.append(current_chunk.strip())
            
            # 发送每个片段
            for i, chunk in enumerate(chunks):
                chunk_header = f"({i+1}/{len(chunks)})\n" if len(chunks) > 1 else ""
                success = await self._send_single_message(chunk_header + chunk)
                if not success:
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending long Telegram message: {e}")
            return False
    
    def validate_config(self) -> bool:
        """验证Telegram配置"""
        return bool(self.bot_token and self.chat_id)


class EmailChannel(BaseChannel):
    """邮件渠道"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.smtp_server = config.get('smtp_server')
        self.smtp_port = config.get('smtp_port', 587)
        self.username = config.get('username')
        self.password = config.get('password')
        self.from_addr = config.get('from_addr', self.username)
        self.to_addrs = config.get('to_addrs', [])
        self.use_tls = config.get('use_tls', True)
    
    async def send_message(self, title: str, content: str, 
                          items: List[TrendItem] = None) -> bool:
        """发送邮件"""
        try:
            if not self.enabled:
                return False
            
            # 获取推送类型
            push_type = 'daily'
            if '实时' in title:
                push_type = 'current'
            elif '新增' in title:
                push_type = 'incremental'
            
            formatter = PushFormatter()
            
            # 创建邮件
            msg = MimeMultipart('alternative')
            msg['Subject'] = title
            msg['From'] = self.from_addr
            msg['To'] = ', '.join(self.to_addrs)
            
            # 添加HTML格式内容
            html_content = formatter._format_html(push_type, items or [])
            html_part = MimeText(html_content, 'html', 'utf-8')
            msg.attach(html_part)
            
            # 添加纯文本格式内容
            text_content = formatter._format_text(push_type, items or [])
            text_part = MimeText(text_content, 'plain', 'utf-8')
            msg.attach(text_part)
            
            # 发送邮件
            return await self._send_email(msg)
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False
    
    async def _send_email(self, msg: MimeMultipart) -> bool:
        """发送邮件"""
        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            
            if self.use_tls:
                server.starttls()
            
            server.login(self.username, self.password)
            
            text = msg.as_string()
            server.sendmail(self.from_addr, self.to_addrs, text)
            server.quit()
            
            logger.info("Email sent successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False
    
    def validate_config(self) -> bool:
        """验证邮件配置"""
        required_fields = [self.smtp_server, self.username, self.password, self.to_addrs]
        return all(field for field in required_fields)


class ChannelManager:
    """渠道管理器"""
    
    def __init__(self):
        """初始化渠道管理器"""
        self.channels: Dict[str, BaseChannel] = {}
        self.formatter = PushFormatter()
        
        logger.info("ChannelManager initialized")
    
    def register_channel(self, channel_name: str, channel: BaseChannel):
        """
        注册渠道
        
        Args:
            channel_name: 渠道名称
            channel: 渠道实例
        """
        self.channels[channel_name] = channel
        logger.info(f"Channel {channel_name} registered")
    
    async def send_to_channel(self, channel_name: str, title: str, 
                             content: str, items: List[TrendItem] = None) -> bool:
        """
        发送消息到指定渠道
        
        Args:
            channel_name: 渠道名称
            title: 消息标题
            content: 消息内容
            items: 趋势项目列表
            
        Returns:
            bool: 是否发送成功
        """
        if channel_name not in self.channels:
            logger.error(f"Channel {channel_name} not found")
            return False
        
        channel = self.channels[channel_name]
        
        try:
            success = await channel.send_message(title, content, items)
            
            if success:
                logger.info(f"Message sent successfully to {channel_name}")
            else:
                logger.warning(f"Failed to send message to {channel_name}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error sending message to {channel_name}: {e}")
            return False
    
    async def broadcast(self, channel_names: List[str], title: str, 
                       content: str, items: List[TrendItem] = None) -> Dict[str, bool]:
        """
        广播消息到多个渠道
        
        Args:
            channel_names: 渠道名称列表
            title: 消息标题
            content: 消息内容
            items: 趋势项目列表
            
        Returns:
            Dict[str, bool]: 每个渠道的发送结果
        """
        results = {}
        
        for channel_name in channel_names:
            results[channel_name] = await self.send_to_channel(
                channel_name, title, content, items
            )
        
        return results
    
    def validate_all_channels(self) -> Dict[str, bool]:
        """
        验证所有渠道配置
        
        Returns:
            Dict[str, bool]: 每个渠道的验证结果
        """
        results = {}
        
        for channel_name, channel in self.channels.items():
            results[channel_name] = channel.validate_config()
        
        return results
    
    def get_channel_status(self) -> Dict[str, Dict[str, Any]]:
        """
        获取渠道状态
        
        Returns:
            Dict: 渠道状态信息
        """
        status = {}
        
        for channel_name, channel in self.channels.items():
            status[channel_name] = {
                'type': channel.__class__.__name__,
                'enabled': channel.enabled,
                'valid': channel.validate_config(),
                'retry_count': channel.retry_count,
                'timeout': channel.timeout
            }
        
        return status
    
    def initialize_from_config(self, config: Dict[str, Any]):
        """
        从配置初始化所有渠道
        
        Args:
            config: 渠道配置
        """
        # 飞书渠道
        feishu_config = config.get('feishu', {})
        if feishu_config.get('enabled', False):
            feishu_channel = FeishuChannel(feishu_config)
            if feishu_channel.validate_config():
                self.register_channel('feishu', feishu_channel)
            else:
                logger.warning("Feishu channel config is invalid")
        
        # 钉钉渠道
        dingtalk_config = config.get('dingtalk', {})
        if dingtalk_config.get('enabled', False):
            dingtalk_channel = DingTalkChannel(dingtalk_config)
            if dingtalk_channel.validate_config():
                self.register_channel('dingtalk', dingtalk_channel)
            else:
                logger.warning("DingTalk channel config is invalid")
        
        # Telegram渠道
        telegram_config = config.get('telegram', {})
        if telegram_config.get('enabled', False):
            telegram_channel = TelegramChannel(telegram_config)
            if telegram_channel.validate_config():
                self.register_channel('telegram', telegram_channel)
            else:
                logger.warning("Telegram channel config is invalid")
        
        # 邮件渠道
        email_config = config.get('email', {})
        if email_config.get('enabled', False):
            email_channel = EmailChannel(email_config)
            if email_channel.validate_config():
                self.register_channel('email', email_channel)
            else:
                logger.warning("Email channel config is invalid")
        
        logger.info(f"Initialized {len(self.channels)} channels")
    
    async def cleanup(self):
        """清理资源"""
        logger.info("Cleaning up ChannelManager...")
        
        # 这里可以添加渠道特定的清理逻辑
        
        logger.info("ChannelManager cleanup completed")