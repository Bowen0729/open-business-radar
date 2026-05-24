"""邮箱通知服务

通过SMTP发送邮件通知。
"""

import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class EmailNotifier:
    """邮箱通知器"""

    def __init__(self, smtp_server: Optional[str] = None, smtp_port: int = 587, 
                 smtp_user: Optional[str] = None, smtp_password: Optional[str] = None,
                 from_email: Optional[str] = None):
        """初始化邮箱通知器

        Args:
            smtp_server: SMTP服务器地址
            smtp_port: SMTP服务器端口
            smtp_user: SMTP用户名
            smtp_password: SMTP密码
            from_email: 发件人邮箱
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.smtp_user = smtp_user
        self.smtp_password = smtp_password
        self.from_email = from_email

    def is_available(self) -> bool:
        """检查邮箱通知是否可用

        Returns:
            bool: 是否可用
        """
        return bool(self.smtp_server and self.smtp_user and self.smtp_password and self.from_email)

    def send_email(self, to_email: str, subject: str, body: str, is_html: bool = False) -> bool:
        """发送邮件

        Args:
            to_email: 收件人邮箱
            subject: 邮件主题
            body: 邮件内容
            is_html: 是否为HTML格式

        Returns:
            bool: 是否发送成功
        """
        if not self.is_available():
            logger.warning("Email notifier not configured")
            return False

        try:
            # 创建邮件
            msg = MIMEMultipart()
            msg['From'] = self.from_email
            msg['To'] = to_email
            msg['Subject'] = subject

            # 添加邮件内容
            if is_html:
                msg.attach(MIMEText(body, 'html', 'utf-8'))
            else:
                msg.attach(MIMEText(body, 'plain', 'utf-8'))

            # 连接SMTP服务器
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)

            logger.info(f"Email sent successfully to {to_email}")
            return True

        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False

    def send_intelligence_notification(self, to_email: str, ai_summary: str, industrial_summary: str) -> bool:
        """发送情报通知邮件

        Args:
            to_email: 收件人邮箱
            ai_summary: AI行业情报摘要
            industrial_summary: 工业情报摘要

        Returns:
            bool: 是否发送成功
        """
        if not self.is_available():
            logger.warning("Email notifier not configured")
            return False

        try:
            # 构建HTML邮件内容
            html_content = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>每日行业情报简报</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            margin-bottom: 30px;
        }
        .section {
            margin-bottom: 30px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 8px;
        }
        .section h2 {
            color: #495057;
            border-bottom: 2px solid #e9ecef;
            padding-bottom: 10px;
        }
        .footer {
            text-align: center;
            color: #6c757d;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #dee2e6;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 每日行业情报简报</h1>
    </div>
    
    <div class="section">
        <h2>🧠 AI行业情报</h2>
        <p>{{ ai_summary }}</p>
    </div>
    
    <div class="section">
        <h2>🔬 科学仪器软件情报</h2>
        <p>{{ industrial_summary }}</p>
    </div>
    
    <div class="footer">
        <p>此邮件由智能分析系统自动发送</p>
    </div>
</body>
</html>
            """

            # 替换摘要内容
            ai_brief = self._get_brief_summary(ai_summary, 500)
            industrial_brief = self._get_brief_summary(industrial_summary, 500)

            html_content = html_content.replace('{{ ai_summary }}', ai_brief)
            html_content = html_content.replace('{{ industrial_summary }}', industrial_brief)

            subject = "【每日行业情报】AI和科学仪器软件领域最新动态"

            return self.send_email(to_email, subject, html_content, is_html=True)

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
        plain_text = plain_text.replace('\n', '<br>')

        if len(plain_text) <= max_length:
            return plain_text
        else:
            return plain_text[:max_length] + "..."


# 全局邮箱通知器实例
email_notifier = None


def init_email_notifier(
    smtp_server: Optional[str] = None,
    smtp_port: int = 587,
    smtp_user: Optional[str] = None,
    smtp_password: Optional[str] = None,
    from_email: Optional[str] = None
) -> EmailNotifier:
    """初始化邮箱通知器

    Args:
        smtp_server: SMTP服务器地址
        smtp_port: SMTP服务器端口
        smtp_user: SMTP用户名
        smtp_password: SMTP密码
        from_email: 发件人邮箱

    Returns:
        EmailNotifier: 邮箱通知器实例
    """
    global email_notifier
    email_notifier = EmailNotifier(
        smtp_server=smtp_server,
        smtp_port=smtp_port,
        smtp_user=smtp_user,
        smtp_password=smtp_password,
        from_email=from_email
    )
    logger.info("Email notifier initialized")
    return email_notifier


def get_email_notifier() -> EmailNotifier:
    """获取邮箱通知器实例

    Returns:
        EmailNotifier: 邮箱通知器实例
    """
    global email_notifier
    if email_notifier is None:
        email_notifier = EmailNotifier()
    return email_notifier
