"""仓库数据模型

定义仓库信息和趋势评分的数据模型。
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class RepoInfo(BaseModel):
    """GitHub 仓库信息模型"""

    id: str = Field(..., description="仓库唯一 ID")
    full_name: str = Field(..., description="仓库全名（owner/repo）")
    name: str = Field(..., description="仓库名称")
    owner: str = Field(..., description="仓库所有者")
    description: Optional[str] = Field(None, description="仓库描述")
    url: str = Field(..., description="仓库 URL")
    language: Optional[str] = Field(None, description="主要编程语言")
    languages: Dict[str, int] = Field(default_factory=dict, description="使用的编程语言及字节数")
    stars: int = Field(0, description="Star 数量")
    forks: int = Field(0, description="Fork 数量")
    open_issues: int = Field(0, description="Open Issues 数量")
    topics: List[str] = Field(default_factory=list, description="仓库 Topics")
    license: Optional[str] = Field(None, description="许可证")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    pushed_at: Optional[datetime] = Field(None, description="最后推送时间")
    readme_content: Optional[str] = Field(None, description="README 内容")

    class Config:
        """Pydantic 配置"""
        from_attributes = True


class TrendScore(BaseModel):
    """趋势评分模型"""

    repo_id: str = Field(..., description="仓库 ID")
    repo_full_name: str = Field(..., description="仓库全名")
    total_score: float = Field(..., description="总趋势评分")
    star_growth_score: float = Field(0.0, description="Star 增长评分")
    fork_growth_score: float = Field(0.0, description="Fork 增长评分")
    activity_score: float = Field(0.0, description="活跃度评分")
    novelty_score: float = Field(0.0, description="新颖度评分")
    calculated_at: datetime = Field(..., description="计算时间")

    class Config:
        """Pydantic 配置"""
        from_attributes = True


class RepoTrendData(BaseModel):
    """仓库趋势历史数据"""

    repo_id: str = Field(..., description="仓库 ID")
    date: datetime = Field(..., description="数据日期")
    stars: int = Field(0, description="Star 数量")
    forks: int = Field(0, description="Fork 数量")
    open_issues: int = Field(0, description="Open Issues 数量")

    class Config:
        """Pydantic 配置"""
        from_attributes = True
