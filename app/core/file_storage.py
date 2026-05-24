"""JSON 文件存储模块

提供简单的 JSON 文件读写功能。
"""

import json
from pathlib import Path
from typing import Any, Optional

from app.utils.logger import get_logger

logger = get_logger(__name__)


def save_json(file_path: str, data: Any) -> None:
    """保存数据到 JSON 文件
    
    Args:
        file_path: 文件路径
        data: 要保存的数据
    """
    path = Path(file_path)
    
    path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Successfully saved data to {file_path}")
    except Exception as e:
        logger.error(f"Failed to save data to {file_path}: {e}")
        raise


def load_json(file_path: str, default: Optional[Any] = None) -> Any:
    """从 JSON 文件加载数据
    
    Args:
        file_path: 文件路径
        default: 文件不存在时的默认返回值
        
    Returns:
        加载的数据，文件不存在时返回 default
    """
    path = Path(file_path)
    
    if not path.exists():
        logger.warning(f"File not found: {file_path}, returning default value")
        return default if default is not None else []
    
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        logger.info(f"Successfully loaded data from {file_path}")
        return data
    except json.JSONDecodeError as e:
        logger.error(f"Failed to decode JSON from {file_path}: {e}")
        return default if default is not None else []
    except Exception as e:
        logger.error(f"Failed to load data from {file_path}: {e}")
        return default if default is not None else []


def get_data_dir() -> Path:
    """获取数据目录路径
    
    Returns:
        数据目录 Path 对象
    """
    project_root = Path(__file__).parent.parent.parent
    data_dir = project_root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir
