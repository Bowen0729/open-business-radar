"""日志工具

统一的日志配置和管理。
"""

import logging
import sys
from typing import Optional


def setup_logging(
    level: int = logging.INFO,
    format_string: Optional[str] = None
) -> None:
    """配置全局日志

    Args:
        level: 日志级别
        format_string: 日志格式字符串
    """
    if format_string is None:
        format_string = (
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    handler.setFormatter(logging.Formatter(format_string))
    
    root_logger.addHandler(handler)
    
    for name in ["app", "app.agents", "app.orchestrator", "app.api"]:
        module_logger = logging.getLogger(name)
        module_logger.setLevel(level)


def get_logger(name: str) -> logging.Logger:
    """获取命名日志器

    Args:
        name: 日志器名称（通常使用 __name__）

    Returns:
        配置好的日志器
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        ))
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
    return logger
