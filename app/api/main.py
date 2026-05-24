"""FastAPI 主应用

定义 API 路由和中间件。
"""

from datetime import datetime
from typing import Dict, Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.utils.logger import get_logger
from app.api.pipeline_api import router as pipeline_router
from app.api.pipeline_status_api import router as pipeline_status_router
from app.api.trending_api import router as trending_router
from app.api.opportunity_api import router as opportunity_router
from app.api.daily_insight_api import router as daily_insight_router
from app.api.intelligence_api import router as intelligence_router
from app.api.multi_agent_api import router as multi_agent_router
from app.api.scheduler_api import router as scheduler_router
from app.services.wechat_notifier import init_wechat_notifier
from app.services.email_notifier import init_email_notifier
from app.configs.settings import settings

logger = get_logger(__name__)

app = FastAPI(
    title="Open Business Radar API",
    description="从 GitHub Trending 发现技术趋势和商业机会的 API",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pipeline_router)
app.include_router(pipeline_status_router)
app.include_router(trending_router)
app.include_router(opportunity_router)
app.include_router(daily_insight_router)
app.include_router(intelligence_router)
app.include_router(multi_agent_router)
app.include_router(scheduler_router)

# 初始化微信通知器
init_wechat_notifier(settings.wechat_webhook_url)
logger.info("WeChat notifier initialized")

# 初始化邮箱通知器
init_email_notifier(
    smtp_server=settings.smtp_server,
    smtp_port=settings.smtp_port,
    smtp_user=settings.smtp_user,
    smtp_password=settings.smtp_password,
    from_email=settings.from_email
)
logger.info("Email notifier initialized")


@app.get("/health")
async def health_check() -> Dict[str, Any]:
    """健康检查接口

    Returns:
        服务健康状态
    """
    return {
        "status": "healthy",
        "version": "0.1.0",
        "timestamp": datetime.utcnow().isoformat()
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
