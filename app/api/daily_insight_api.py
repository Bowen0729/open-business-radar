"""Daily Insight API

提供每日洞察数据接口。
"""

from typing import Dict, Any
from fastapi import APIRouter

from app.utils.logger import get_logger
from app.core.file_storage import load_json, get_data_dir

logger = get_logger(__name__)

router = APIRouter(
    prefix="",
    tags=["daily-insight"],
    responses={404: {"description": "Not found"}},
)


@router.get("/daily-insight")
async def get_daily_insight() -> Dict[str, Any]:
    """获取每日洞察
    
    Returns:
        每日洞察数据
    """
    logger.info("Fetching daily insight data")
    
    data_dir = get_data_dir()
    insight_file = data_dir / "daily_insight.json"
    
    insight_data = load_json(str(insight_file), default={
        "date": "",
        "summary": "暂无数据，请先运行 Pipeline 生成数据。",
        "total_repos": 0,
        "high_potential_count": 0,
        "top_language": "Unknown"
    })
    
    logger.info("Returning daily insight")
    
    return insight_data
