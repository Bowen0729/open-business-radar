"""微信通知服务

通过企业微信机器人发送通知消息。
"""

import logging
import requests
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class WeChatNotifier:
    """微信通知器"""

    def __init__(self, webhook_url: Optional[str] = None):
        """初始化微信通知器

        Args:
            webhook_url: 企业微信机器人的webhook URL
        """
        self.webhook_url = webhook_url

    def is_available(self) -> bool:
        """检查微信通知是否可用

        Returns:
            bool: 是否可用
        """
        return bool(self.webhook_url)

    def send_text_message(self, content: str) -> bool:
        """发送文本消息

        Args:
            content: 消息内容

        Returns:
            bool: 是否发送成功
        """
        if not self.webhook_url:
            logger.warning("WeChat webhook URL not configured")
            return False

        try:
            data = {
                "msgtype": "text",
                "text": {
                    "content": content
                }
            }

            response = requests.post(
                self.webhook_url,
                json=data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )

            result = response.json()
            if result.get("errcode") == 0:
                logger.info("WeChat message sent successfully")
                return True
            else:
                logger.error(f"Failed to send WeChat message: {result.get('errmsg')}")
                return False

        except Exception as e:
            logger.error(f"Error sending WeChat message: {e}")
            return False

    def send_markdown_message(self, content: str) -> bool:
        """发送Markdown消息

        Args:
            content: Markdown格式的消息内容

        Returns:
            bool: 是否发送成功
        """
        if not self.webhook_url:
            logger.warning("WeChat webhook URL not configured")
            return False

        try:
            data = {
                "msgtype": "markdown",
                "markdown": {
                    "content": content
                }
            }

            response = requests.post(
                self.webhook_url,
                json=data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )

            result = response.json()
            if result.get("errcode") == 0:
                logger.info("WeChat Markdown message sent successfully")
                return True
            else:
                logger.error(f"Failed to send WeChat Markdown message: {result.get('errmsg')}")
                return False

        except Exception as e:
            logger.error(f"Error sending WeChat Markdown message: {e}")
            return False

    def send_intelligence_notification(self, ai_summary: str, industrial_summary: str) -> bool:
        """发送情报通知

        Args:
            ai_summary: AI行业情报摘要
            industrial_summary: 工业情报摘要

        Returns:
            bool: 是否发送成功
        """
        if not self.webhook_url:
            logger.warning("WeChat webhook URL not configured")
            return False

        try:
            # 构建Markdown消息
            markdown_content = """
## 📊 每日行业情报简报

### 🧠 AI行业情报
%s

### 🔬 科学仪器软件情报
%s

> 此消息由智能分析系统自动发送
            """

            # 截取摘要部分
            ai_brief = self._get_brief_summary(ai_summary, 200)
            industrial_brief = self._get_brief_summary(industrial_summary, 200)

            markdown_content = markdown_content % (ai_brief, industrial_brief)

            return self.send_markdown_message(markdown_content)

        except Exception as e:
            logger.error(f"Error sending intelligence notification: {e}")
            return False

    def _get_brief_summary(self, content: str, max_length: int) -> str:
        """获取摘要的简短版本

        Args:
            content: 原始内容
            max_length: 最大长度

        Returns:
            str: 简短摘要
        """
        if not content:
            return "暂无数据"

        # 移除Markdown格式
        import re
        plain_text = re.sub(r'[#*`]', '', content)
        plain_text = plain_text.replace('\n', ' ')

        if len(plain_text) <= max_length:
            return plain_text
        else:
            return plain_text[:max_length] + "..."


# 全局微信通知器实例
wechat_notifier = None


def init_wechat_notifier(webhook_url: Optional[str] = None) -> WeChatNotifier:
    """初始化微信通知器

    Args:
        webhook_url: 企业微信机器人的webhook URL

    Returns:
        WeChatNotifier: 微信通知器实例
    """
    global wechat_notifier
    wechat_notifier = WeChatNotifier(webhook_url)
    logger.info("WeChat notifier initialized")
    return wechat_notifier


def get_wechat_notifier() -> WeChatNotifier:
    """获取微信通知器实例

    Returns:
        WeChatNotifier: 微信通知器实例
    """
    global wechat_notifier
    if wechat_notifier is None:
        wechat_notifier = WeChatNotifier()
    return wechat_notifier
