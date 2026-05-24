"""Pipeline Status API

查询 Pipeline 执行状态的接口。
"""

from typing import Dict, Any
from fastapi import APIRouter

from app.core.pipeline_state import pipeline_state
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="",
    tags=["pipeline"],
    responses={404: {"description": "Not found"}},
)


@router.get("/pipeline-status")
async def get_pipeline_status() -> Dict[str, Any]:
    """获取 Pipeline 执行状态
    
    返回当前任务的执行状态、进度和消息。
    
    Returns:
        包含状态信息的字典：
        - status: idle | running | completed | failed
        - current_step: 当前步骤名称
        - progress: 进度百分比 (0-100)
        - message: 进度消息
        - error: 错误信息（如果失败）
        - start_time: 开始时间（ISO格式）
        - end_time: 结束时间（ISO格式）
        - duration_seconds: 执行时长（秒）
    """
    logger.info("Pipeline status requested")
    return pipeline_state.get_status()


@router.post("/pipeline-reset")
async def reset_pipeline_status() -> Dict[str, Any]:
    """重置 Pipeline 状态
    
    将状态重置为初始状态。
    
    Returns:
        重置后的状态信息
    """
    logger.info("Pipeline status reset requested")
    pipeline_state.reset()
    return {
        "status": "success",
        "message": "Pipeline state reset",
        "state": pipeline_state.get_status()
    }
