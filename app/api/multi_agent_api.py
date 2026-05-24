"""多Agent分析 API

提供独立的多Agent分析接口。
"""

import json
import logging
from typing import Dict, Any
from fastapi import APIRouter

from app.orchestrator import AgentOrchestrator
from app.core.file_storage import save_json, load_json, get_data_dir
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="",
    tags=["multi-agent"],
    responses={404: {"description": "Not found"}},
)

agent_orchestrator = AgentOrchestrator()


@router.post("/run-multi-agent")
async def run_multi_agent_analysis() -> Dict[str, Any]:
    """执行多Agent分析
    
    独立执行多Agent分析流程，不依赖Pipeline的其他步骤。
    
    Returns:
        分析结果
    """
    logger.info("=" * 60)
    logger.info("Starting multi-agent analysis via API")
    logger.info("=" * 60)
    
    try:
        data_dir = get_data_dir()
        
        logger.info("Loading data files...")
        trending_data = load_json(str(data_dir / "trending.json"), default=[])
        logger.info(f"Loaded {len(trending_data) if trending_data else 0} trending repos")
        
        opportunities_data = load_json(str(data_dir / "opportunities.json"), default=[])
        logger.info(f"Loaded {len(opportunities_data) if opportunities_data else 0} opportunities")
        
        daily_insight_data = load_json(str(data_dir / "daily_insight.json"), default={})
        logger.info(f"Loaded daily insight: {bool(daily_insight_data)}")
        
        context = {
            "github_trending": json.dumps(trending_data[:10] if trending_data else [], ensure_ascii=False),
            "news_data": daily_insight_data.get("summary", ""),
            "opportunities": opportunities_data[:10] if opportunities_data else []
        }
        
        logger.info("-" * 60)
        logger.info("Starting Agent execution chain...")
        logger.info("-" * 60)
        
        result = await agent_orchestrator.run_agents(context)
        
        logger.info("-" * 60)
        logger.info("Saving results to insight.json...")
        
        insight_file = data_dir / "insight.json"
        save_json(str(insight_file), result)
        
        logger.info("=" * 60)
        logger.info("Multi-agent analysis completed successfully")
        logger.info("=" * 60)
        
        return {
            "status": "success",
            "message": "Multi-agent analysis completed",
            "data": result
        }
        
    except Exception as e:
        logger.error("=" * 60)
        logger.error(f"Multi-agent analysis failed: {e}")
        logger.error("=" * 60)
        import traceback
        logger.error(traceback.format_exc())
        return {
            "status": "error",
            "message": f"Analysis failed: {str(e)}"
        }


@router.get("/multi-agent-result")
async def get_multi_agent_result() -> Dict[str, Any]:
    """获取多Agent分析结果
    
    Returns:
        最新的多Agent分析结果
    """
    logger.info("Fetching multi-agent analysis result")
    
    data_dir = get_data_dir()
    insight_file = data_dir / "insight.json"
    
    result = load_json(str(insight_file), default={
        "trend_analysis": {},
        "intelligence_analysis": {},
        "opportunity_analysis": {},
        "risk_analysis": {},
        "report": {},
        "meta": {}
    })
    
    return result


@router.get("/multi-agent-status")
async def get_multi_agent_status() -> Dict[str, Any]:
    """获取多Agent系统状态
    
    Returns:
        各个Agent的可用状态
    """
    logger.info("Fetching multi-agent status")
    
    status = agent_orchestrator.get_agent_status()
    
    return {
        "status": "healthy",
        "agents": status,
        "all_available": all(status.values())
    }
