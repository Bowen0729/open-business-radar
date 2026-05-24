"""数据库配置

SQLAlchemy 基础配置和会话管理。
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

from app.configs.settings import settings

# 创建数据库引擎
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    echo=settings.DEBUG
)

# 创建会话工厂
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# 声明基类
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """获取数据库会话

    Yields:
        SQLAlchemy Session 对象

    Usage:
        用于 FastAPI 依赖注入::

            @app.get("/items/")
            def read_items(db: Session = Depends(get_db)):
                ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """初始化数据库

    创建所有定义的表结构。

    TODO:
        - 添加迁移支持（Alembic）
        - 添加初始数据种子
    """
    Base.metadata.create_all(bind=engine)


def close_db() -> None:
    """关闭数据库连接"""
    engine.dispose()
