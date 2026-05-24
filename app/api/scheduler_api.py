"""定时任务管理 API

提供定时任务的创建、编辑、删除和查询接口。
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query

from app.utils.logger import get_logger
from app.scheduler.scheduler import TaskScheduler, init_scheduler
from app.services.wechat_notifier import get_wechat_notifier
from app.services.email_notifier import get_email_notifier
from app.services.scheduler_tasks import run_intelligence_task
from app.configs.settings import settings

logger = get_logger(__name__)

router = APIRouter(
    prefix="/scheduler",
    tags=["scheduler"],
    responses={404: {"description": "Not found"}},
)

# 全局调度器实例
_scheduler: Optional[TaskScheduler] = None


def get_scheduler() -> TaskScheduler:
    """获取调度器实例"""
    global _scheduler
    if _scheduler is None:
        _scheduler = init_scheduler()
        _scheduler.start()
    return _scheduler


@router.get("/tasks")
async def get_tasks() -> List[Dict[str, Any]]:
    """获取所有定时任务
    
    Returns:
        任务列表
    """
    try:
        scheduler = get_scheduler()
        tasks = scheduler.get_scheduled_tasks()
        logger.info(f"Returning {len(tasks)} tasks")
        return tasks
    except Exception as e:
        logger.error(f"Error getting tasks: {e}")
        raise HTTPException(status_code=500, detail="Failed to get tasks")


@router.post("/tasks")
async def create_task(
    task_id: str = Query(..., description="任务ID"),
    hour: int = Query(..., ge=0, le=23, description="执行小时"),
    minute: int = Query(..., ge=0, le=59, description="执行分钟"),
    task_type: str = Query(..., description="任务类型: intelligence"),
) -> Dict[str, Any]:
    """创建定时任务
    
    Args:
        task_id: 任务ID
        hour: 执行小时
        minute: 执行分钟
        task_type: 任务类型
    
    Returns:
        创建结果
    """
    try:
        scheduler = get_scheduler()
        
        # 选择任务函数
        if task_type == "intelligence":
            task_func = run_intelligence_task
        else:
            raise HTTPException(status_code=400, detail="Invalid task type")
        
        # 添加任务
        scheduler.add_daily_task(
            task_id=task_id,
            func=task_func,
            hour=hour,
            minute=minute
        )
        
        logger.info(f"Created task {task_id} at {hour:02d}:{minute:02d}")
        
        return {
            "status": "success",
            "message": f"Task {task_id} created successfully",
            "task": {
                "id": task_id,
                "hour": hour,
                "minute": minute,
                "type": task_type
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating task: {e}")
        raise HTTPException(status_code=500, detail="Failed to create task")


@router.delete("/tasks/{task_id}")
async def delete_task(task_id: str) -> Dict[str, Any]:
    """删除定时任务
    
    Args:
        task_id: 任务ID
    
    Returns:
        删除结果
    """
    try:
        scheduler = get_scheduler()
        success = scheduler.remove_task(task_id)
        
        if success:
            logger.info(f"Deleted task {task_id}")
            return {
                "status": "success",
                "message": f"Task {task_id} deleted successfully"
            }
        else:
            raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting task: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete task")


@router.post("/test-notification")
async def test_notification(channel: str = Query("wechat", description="通知渠道: wechat, email")) -> Dict[str, Any]:
    """测试通知
    
    Args:
        channel: 通知渠道
    
    Returns:
        测试结果
    """
    try:
        if channel == "wechat":
            notifier = get_wechat_notifier()
            
            if not notifier.is_available():
                return {
                    "status": "error",
                    "message": "WeChat notifier not configured"
                }
            
            # 发送测试消息
            success = notifier.send_text_message(
                "【测试消息】智能分析系统微信通知功能测试\n\n这是一条测试消息，确认微信通知功能正常工作。"
            )
            
            if success:
                return {
                    "status": "success",
                    "message": "WeChat test notification sent successfully"
                }
            else:
                return {
                    "status": "error",
                    "message": "Failed to send WeChat test notification"
                }
        elif channel == "email":
            notifier = get_email_notifier()
            
            if not notifier.is_available():
                return {
                    "status": "error",
                    "message": "Email notifier not configured"
                }
            
            if not settings.to_email:
                return {
                    "status": "error",
                    "message": "To email address not configured"
                }
            
            # 发送测试邮件
            success = notifier.send_email(
                settings.to_email,
                "【测试】智能分析系统邮件通知功能",
                "这是一条测试邮件，确认邮件通知功能正常工作。\n\n此邮件由智能分析系统自动发送。"
            )
            
            if success:
                return {
                    "status": "success",
                    "message": f"Email test notification sent successfully to {settings.to_email}"
                }
            else:
                return {
                    "status": "error",
                    "message": "Failed to send email test notification"
                }
        else:
            return {
                "status": "error",
                "message": "Invalid channel"
            }
    except Exception as e:
        logger.error(f"Error testing notification: {e}")
        return {
            "status": "error",
            "message": f"Failed to test notification: {e}"
        }
