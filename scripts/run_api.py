"""启动 API 服务脚本"""

import sys
import logging
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import uvicorn
from app.configs.settings import settings
from app.utils.logger import setup_logging

if __name__ == "__main__":
    setup_logging(level=logging.DEBUG if settings.DEBUG else logging.INFO)
    
    uvicorn.run(
        "app.api.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
        log_level="debug" if settings.DEBUG else "info"
    )
