"""商业机会数据模型

定义商业机会的数据模型。
"""

from datetime import datetime
from typing import Optional, List
from enum import Enum
from pydantic import BaseModel, Field


class OpportunityType(str, Enum):
    """商业机会类型枚举"""

    SAAS = "saas"
    CONSULTING = "consulting"
    PRODUCT = "product"
    SERVICE = "service"
    CONTENT = "content"
    TOOL = "tool"
    OTHER = "other"


class BusinessOpportunity(BaseModel):
    """商业机会模型"""

    id: str = Field(..., description="机会唯一 ID")
    repo_id: str = Field(..., description="关联仓库 ID")
    repo_full_name: str = Field(..., description="关联仓库全名")
    opportunity_type: str = Field(..., description="机会类型")
    title: str = Field(..., description="机会标题")
    description: str = Field(..., description="机会描述")
    target_market: str = Field(..., description="目标市场")
    potential_value: float = Field(0.0, description="潜在价值（估算）")
    confidence_score: float = Field(
        0.0,
        ge=0.0,
        le=1.0,
        description="置信度（0-1）"
    )
    key_insights: List[str] = Field(
        default_factory=list,
        description="关键洞察"
    )
    risks: List[str] = Field(
        default_factory=list,
        description="潜在风险"
    )
    created_at: datetime = Field(..., description="创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")

    class Config:
        """Pydantic 配置"""
        from_attributes = True


class OpportunityAnalysis(BaseModel):
    """商业机会分析结果"""

    repo_id: str = Field(..., description="仓库 ID")
    repo_full_name: str = Field(..., description="仓库全名")
    opportunities: List[BusinessOpportunity] = Field(
        default_factory=list,
        description="识别的商业机会"
    )
    market_summary: str = Field("", description="市场概况")
    competitive_analysis: str = Field("", description="竞争分析")
    recommendations: List[str] = Field(
        default_factory=list,
        description="建议"
    )
    analyzed_at: datetime = Field(..., description="分析时间")

    class Config:
        """Pydantic 配置"""
        from_attributes = True
