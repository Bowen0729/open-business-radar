"""Opportunity API

提供商业机会数据接口。
"""

from typing import List, Dict, Any
from fastapi import APIRouter

from app.utils.logger import get_logger
from app.core.file_storage import load_json, get_data_dir

logger = get_logger(__name__)

router = APIRouter(
    prefix="",
    tags=["opportunities"],
    responses={404: {"description": "Not found"}},
)


@router.get("/opportunities")
async def get_opportunities() -> List[Dict[str, Any]]:
    """获取商业机会列表
    
    Returns:
        商业机会列表
    """
    logger.info("Fetching opportunities data")
    
    data_dir = get_data_dir()
    opportunities_file = data_dir / "opportunities.json"
    
    opportunities_data = load_json(str(opportunities_file), default=[])
    
    logger.info(f"Returning {len(opportunities_data)} business opportunities")
    
    return opportunities_data
