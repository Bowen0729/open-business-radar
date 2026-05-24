"""Trending API

提供 GitHub Trending 数据接口。
"""

from typing import List, Dict, Any
from fastapi import APIRouter

from app.utils.logger import get_logger
from app.core.file_storage import load_json, get_data_dir

logger = get_logger(__name__)

router = APIRouter(
    prefix="",
    tags=["trending"],
    responses={404: {"description": "Not found"}},
)


@router.get("/trending")
async def get_trending() -> List[Dict[str, Any]]:
    """获取 GitHub Trending 列表
    
    Returns:
        Trending 仓库列表
    """
    logger.info("Fetching trending data")
    
    data_dir = get_data_dir()
    trending_file = data_dir / "trending.json"
    
    trending_data = load_json(str(trending_file), default=[])
    
    logger.info(f"Returning {len(trending_data)} trending repositories")
    
    return trending_data
