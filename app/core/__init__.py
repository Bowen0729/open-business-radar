"""核心模块

包含状态管理和核心功能。
"""

from app.core.pipeline_state import pipeline_state, PipelineStatus
from app.core.file_storage import save_json, load_json, get_data_dir

__all__ = [
    "pipeline_state",
    "PipelineStatus",
    "save_json",
    "load_json",
    "get_data_dir"
]
