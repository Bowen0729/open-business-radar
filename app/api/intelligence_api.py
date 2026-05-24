"""情报与报告 API

提供每日行业情报和深度调研报告的 RESTful 接口。
"""

from typing import List, Dict, Any
from fastapi import APIRouter
from fastapi.concurrency import run_in_threadpool

from app.utils.logger import get_logger
from app.core.file_storage import load_json, get_data_dir, save_json
from app.services.intelligence_service import IntelligenceService, IntelligenceError

logger = get_logger(__name__)

router = APIRouter(
    prefix="",
    tags=["intelligence"],
    responses={404: {"description": "Not found"}},
)


@router.get("/intelligence")
async def get_intelligence() -> Dict[str, Any]:
    """获取每日行业情报
    
    Returns:
        每日情报数据
    """
    logger.info("Fetching intelligence data")
    
    data_dir = get_data_dir()
    intelligence_file = data_dir / "intelligence.json"
    
    intelligence_data = load_json(str(intelligence_file), default={
        "date": "",
        "ai_insights": [],
        "industrial_insights": [],
        "ai_summary": "",
        "industrial_summary": ""
    })
    
    logger.info(f"Returning intelligence data for date: {intelligence_data.get('date')}")
    
    return intelligence_data


@router.post("/intelligence/ai")
async def generate_ai_intelligence() -> Dict[str, Any]:
    """生成AI领域情报
    
    Returns:
        生成结果
    """
    logger.info("Generating AI intelligence...")
    
    try:
        service = IntelligenceService()
        
        if not service.is_available():
            return {"status": "error", "message": "OpenAI API key not configured"}
        
        # 直接调用大模型生成情报，不依赖外部数据源
        result = await service.generate_ai_intelligence()
        
        current_data = load_current_intelligence()
        current_data["ai_summary"] = result.get("summary", "")
        current_data["ai_insights"] = result.get("insights", [])
        current_data["date"] = get_current_date()
        
        save_intelligence_data(current_data)
        
        return {"status": "success", "message": "AI intelligence generated", "data": result}
        
    except IntelligenceError as e:
        logger.error(f"Failed to generate AI intelligence: {e}")
        return {"status": "error", "message": str(e)}
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"status": "error", "message": f"Unexpected error: {e}"}


@router.post("/intelligence/industrial")
async def generate_industrial_intelligence() -> Dict[str, Any]:
    """生成工业与检测领域情报
    
    Returns:
        生成结果
    """
    logger.info("Generating industrial intelligence...")
    
    try:
        service = IntelligenceService()
        
        if not service.is_available():
            return {"status": "error", "message": "OpenAI API key not configured"}
        
        # 直接调用大模型生成情报，不依赖外部数据源
        result = await service.generate_industrial_intelligence()
        
        current_data = load_current_intelligence()
        current_data["industrial_summary"] = result.get("summary", "")
        current_data["industrial_insights"] = result.get("insights", [])
        current_data["date"] = get_current_date()
        
        save_intelligence_data(current_data)
        
        return {"status": "success", "message": "Industrial intelligence generated", "data": result}
        
    except IntelligenceError as e:
        logger.error(f"Failed to generate industrial intelligence: {e}")
        return {"status": "error", "message": str(e)}
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"status": "error", "message": f"Unexpected error: {e}"}


@router.post("/intelligence/ai-programming")
async def generate_ai_programming_intelligence() -> Dict[str, Any]:
    """生成AI编程最佳实践情报
    
    Returns:
        生成结果
    """
    logger.info("Generating AI programming intelligence...")
    
    try:
        service = IntelligenceService()
        
        if not service.is_available():
            return {"status": "error", "message": "OpenAI API key not configured"}
        
        # 直接调用大模型生成情报，不依赖外部数据源
        result = await service.generate_ai_programming_intelligence()
        
        current_data = load_current_intelligence()
        current_data["ai_programming_summary"] = result.get("summary", "")
        current_data["ai_programming_insights"] = result.get("insights", [])
        current_data["date"] = get_current_date()
        
        save_intelligence_data(current_data)
        
        return {"status": "success", "message": "AI programming intelligence generated", "data": result}
        
    except IntelligenceError as e:
        logger.error(f"Failed to generate AI programming intelligence: {e}")
        return {"status": "error", "message": str(e)}
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"status": "error", "message": f"Unexpected error: {e}"}


@router.post("/intelligence/all")
async def generate_all_intelligence() -> Dict[str, Any]:
    """生成所有领域情报
    
    Returns:
        生成结果
    """
    logger.info("Generating all intelligence...")
    
    try:
        service = IntelligenceService()
        
        if not service.is_available():
            return {"status": "error", "message": "OpenAI API key not configured"}
        
        # 直接调用大模型生成情报，不依赖外部数据源
        intelligence = await service.generate_all_intelligence()
        
        return {"status": "success", "message": "All intelligence generated", "data": intelligence.model_dump()}
        
    except IntelligenceError as e:
        logger.error(f"Failed to generate intelligence: {e}")
        return {"status": "error", "message": str(e)}
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"status": "error", "message": f"Unexpected error: {e}"}


def load_current_intelligence() -> Dict[str, Any]:
    """加载当前情报数据"""
    data_dir = get_data_dir()
    intelligence_file = data_dir / "intelligence.json"
    return load_json(str(intelligence_file), default={
        "date": "",
        "ai_insights": [],
        "industrial_insights": [],
        "ai_summary": "",
        "industrial_summary": ""
    })


def save_intelligence_data(data: Dict[str, Any]) -> None:
    """保存情报数据"""
    data_dir = get_data_dir()
    intelligence_file = data_dir / "intelligence.json"
    save_json(str(intelligence_file), data)


def get_current_date() -> str:
    """获取当前日期"""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


@router.get("/intelligence/monthly")
async def get_monthly_intelligence(month: str = None) -> Dict[str, Any]:
    """获取月度情报分析
    
    Args:
        month: 月份 (YYYY-MM格式)，默认为当前月份
        
    Returns:
        月度情报数据
    """
    from datetime import datetime
    
    if not month:
        month = datetime.now().strftime("%Y-%m")
    
    logger.info(f"Fetching monthly intelligence for {month}")
    
    try:
        service = IntelligenceService()
        monthly_data = service.load_monthly_intelligence(month)
        
        if monthly_data:
            return {
                "status": "success",
                "data": monthly_data.model_dump()
            }
        else:
            return {
                "status": "not_found",
                "message": f"月度情报 {month} 不存在，请先生成",
                "data": None
            }
    except Exception as e:
        logger.error(f"Failed to load monthly intelligence: {e}")
        return {"status": "error", "message": str(e)}


@router.post("/intelligence/monthly")
async def generate_monthly_intelligence(month: str = None) -> Dict[str, Any]:
    """生成月度情报分析
    
    Args:
        month: 月份 (YYYY-MM格式)，默认为当前月份
        
    Returns:
        生成结果
    """
    from datetime import datetime
    
    if not month:
        month = datetime.now().strftime("%Y-%m")
    
    logger.info(f"Generating monthly intelligence for {month}")
    
    try:
        service = IntelligenceService()
        
        if not service.is_available():
            return {"status": "error", "message": "OpenAI API key not configured"}
        
        monthly_data = await service.generate_monthly_intelligence(month)
        
        return {
            "status": "success",
            "message": f"月度情报 {month} 生成成功",
            "data": monthly_data.model_dump()
        }
        
    except IntelligenceError as e:
        logger.error(f"Failed to generate monthly intelligence: {e}")
        return {"status": "error", "message": str(e)}
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"status": "error", "message": f"Unexpected error: {e}"}
