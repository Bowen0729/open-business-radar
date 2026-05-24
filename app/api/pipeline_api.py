"""Pipeline API

手动触发数据分析流程的接口。
"""

import threading
from typing import Dict, Any
from fastapi import APIRouter

from app.utils.logger import get_logger
from app.core.pipeline_state import pipeline_state
from app.services.pipeline_service import PipelineService

logger = get_logger(__name__)

router = APIRouter(
    prefix="",
    tags=["pipeline"],
    responses={404: {"description": "Not found"}},
)


def _run_pipeline_in_thread() -> None:
    """在后台线程中运行 pipeline"""
    import asyncio
    
    logger.info("Pipeline thread started")
    
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            service = PipelineService()
            loop.run_until_complete(service.run_pipeline())
        finally:
            loop.close()
            
    except Exception as e:
        logger.error(f"Pipeline thread failed: {e}")


@router.post("/run-pipeline")
async def run_pipeline() -> Dict[str, Any]:
    """手动触发数据分析流程
    
    后台线程执行完整的数据处理流程，避免阻塞接口。
    
    Returns:
        包含状态和消息的字典
    """
    logger.info("Received request to trigger pipeline")
    
    if pipeline_state.is_running():
        logger.info("Pipeline already running, rejecting request")
        return {
            "status": "running",
            "message": "Pipeline already running",
            "current_state": pipeline_state.get_status()
        }
    
    thread = threading.Thread(target=_run_pipeline_in_thread, daemon=True)
    thread.start()
    
    logger.info("Pipeline execution started in background thread")
    
    return {
        "status": "started",
        "message": "Pipeline execution started"
    }
