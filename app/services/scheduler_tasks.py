"""定时任务执行服务

定义所有可执行的定时任务函数。
"""

from app.utils.logger import get_logger
from app.services.email_notifier import get_email_notifier
from app.services.intelligence_service import IntelligenceService
from app.configs.settings import settings

logger = get_logger(__name__)


async def run_intelligence_task() -> None:
    """执行情报任务并发送通知"""
    logger.info("Running intelligence task...")
    
    try:
        # 生成情报
        intelligence_service = IntelligenceService()
        if not intelligence_service.is_available():
            logger.warning("Intelligence service not available")
            return
        
        # 生成AI情报
        ai_result = await intelligence_service.generate_ai_intelligence()
        ai_summary = ai_result.get("summary", "")
        
        # 生成工业情报
        industrial_result = await intelligence_service.generate_industrial_intelligence()
        industrial_summary = industrial_result.get("summary", "")
        
        # 发送邮箱通知
        email_notifier = get_email_notifier()
        if email_notifier.is_available() and settings.to_email:
            success = email_notifier.send_intelligence_notification(
                settings.to_email, ai_summary, industrial_summary
            )
            if success:
                logger.info(f"Email intelligence notification sent successfully to {settings.to_email}")
            else:
                logger.warning("Failed to send email intelligence notification")
                
    except Exception as e:
        logger.error(f"Error running intelligence task: {e}")
