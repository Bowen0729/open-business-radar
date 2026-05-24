"""Pipeline 状态管理

管理 Pipeline 执行状态的线程安全状态管理器。
"""

import threading
from datetime import datetime
from typing import Dict, Any, Optional
from enum import Enum

from app.utils.logger import get_logger

logger = get_logger(__name__)


class PipelineStatus(str, Enum):
    """Pipeline 状态枚举"""
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class PipelineState:
    """Pipeline 状态管理器
    
    线程安全的状态管理，用于跟踪 pipeline 执行进度。
    """
    
    def __init__(self):
        """初始化状态管理器"""
        self._status = PipelineStatus.IDLE
        self._current_step = ""
        self._progress = 0
        self._message = ""
        self._error: Optional[str] = None
        self._start_time: Optional[datetime] = None
        self._end_time: Optional[datetime] = None
        self._lock = threading.Lock()
    
    def start(self) -> None:
        """开始执行 pipeline"""
        with self._lock:
            self._status = PipelineStatus.RUNNING
            self._current_step = "初始化"
            self._progress = 0
            self._message = "Pipeline 开始执行"
            self._error = None
            self._start_time = datetime.utcnow()
            self._end_time = None
        
        logger.info("Pipeline started")
    
    def update(self, step: str, progress: int, message: str) -> None:
        """更新 pipeline 执行进度
        
        Args:
            step: 当前步骤名称
            progress: 进度百分比 (0-100)
            message: 进度消息
        """
        with self._lock:
            self._current_step = step
            self._progress = max(0, min(100, progress))
            self._message = message
        
        logger.info(f"Pipeline progress: {progress}% - {step} - {message}")
    
    def complete(self) -> None:
        """标记 pipeline 完成"""
        with self._lock:
            self._status = PipelineStatus.COMPLETED
            self._current_step = "完成"
            self._progress = 100
            self._message = "Pipeline 执行完成"
            self._end_time = datetime.utcnow()
        
        logger.info("Pipeline completed successfully")
    
    def fail(self, error: str) -> None:
        """标记 pipeline 失败
        
        Args:
            error: 错误消息
        """
        with self._lock:
            self._status = PipelineStatus.FAILED
            self._error = error
            self._message = f"Pipeline 执行失败: {error}"
            self._end_time = datetime.utcnow()
        
        logger.error(f"Pipeline failed: {error}")
    
    def reset(self) -> None:
        """重置状态"""
        with self._lock:
            self._status = PipelineStatus.IDLE
            self._current_step = ""
            self._progress = 0
            self._message = ""
            self._error = None
            self._start_time = None
            self._end_time = None
        
        logger.info("Pipeline state reset")
    
    def get_status(self) -> Dict[str, Any]:
        """获取当前状态
        
        Returns:
            包含状态信息的字典
        """
        with self._lock:
            result = {
                "status": self._status.value,
                "current_step": self._current_step,
                "progress": self._progress,
                "message": self._message,
            }
            
            if self._error:
                result["error"] = self._error
            
            if self._start_time:
                result["start_time"] = self._start_time.isoformat()
            
            if self._end_time:
                result["end_time"] = self._end_time.isoformat()
                
                # 计算执行时长
                duration = (self._end_time - self._start_time).total_seconds()
                result["duration_seconds"] = round(duration, 2)
            
            return result
    
    def is_running(self) -> bool:
        """检查是否正在运行
        
        Returns:
            是否正在运行
        """
        with self._lock:
            return self._status == PipelineStatus.RUNNING


# 全局单例
pipeline_state = PipelineState()
