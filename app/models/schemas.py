"""API 响应模型

定义 FastAPI 接口的请求和响应模型。
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """健康检查响应"""

    status: str = Field(..., description="服务状态")
    version: str = Field(..., description="API 版本")
    timestamp: datetime = Field(..., description="当前时间")


class TrendingItem(BaseModel):
    """Trending 列表项"""

    id: str = Field(..., description="仓库 ID")
    full_name: str = Field(..., description="仓库全名")
    description: Optional[str] = Field(None, description="描述")
    language: Optional[str] = Field(None, description="编程语言")
    stars: int = Field(0, description="Star 数量")
    stars_today: int = Field(0, description="今日新增 Star")
    url: str = Field(..., description="仓库 URL")
    trend_score: float = Field(0.0, description="趋势评分")


class TrendingResponse(BaseModel):
    """Trending 列表响应"""

    items: List[TrendingItem] = Field(default_factory=list, description="Trending 列表")
    total: int = Field(0, description="总数")
    language: Optional[str] = Field(None, description="筛选语言")
    since: str = Field("daily", description="时间范围")
    generated_at: datetime = Field(..., description="生成时间")


class OpportunityItem(BaseModel):
    """商业机会列表项"""

    id: str = Field(..., description="机会 ID")
    repo_full_name: str = Field(..., description="仓库全名")
    title: str = Field(..., description="机会标题")
    opportunity_type: str = Field(..., description="机会类型")
    potential_value: float = Field(0.0, description="潜在价值")
    confidence_score: float = Field(0.0, description="置信度")
    description: str = Field("", description="描述")


class OpportunityResponse(BaseModel):
    """商业机会列表响应"""

    items: List[OpportunityItem] = Field(default_factory=list, description="机会列表")
    total: int = Field(0, description="总数")
    filters: Dict[str, Any] = Field(default_factory=dict, description="应用筛选")
    generated_at: datetime = Field(..., description="生成时间")


class OpportunityDetailResponse(BaseModel):
    """商业机会详情响应"""

    id: str = Field(..., description="机会 ID")
    repo_id: str = Field(..., description="仓库 ID")
    repo_full_name: str = Field(..., description="仓库全名")
    title: str = Field(..., description="标题")
    opportunity_type: str = Field(..., description="类型")
    description: str = Field(..., description="详细描述")
    target_market: str = Field(..., description="目标市场")
    potential_value: float = Field(0.0, description="潜在价值")
    confidence_score: float = Field(0.0, description="置信度")
    key_insights: List[str] = Field(default_factory=list, description="关键洞察")
    risks: List[str] = Field(default_factory=list, description="风险")
    created_at: datetime = Field(..., description="创建时间")


class DailyInsightResponse(BaseModel):
    """每日洞察响应"""

    date: str = Field(..., description="日期")
    summary: str = Field(..., description="每日总结")
    key_trends: List[str] = Field(default_factory=list, description="关键趋势")
    top_opportunities: List[str] = Field(default_factory=list, description="顶级机会")
    generated_at: datetime = Field(..., description="生成时间")


class ReportRequest(BaseModel):
    """报告生成请求"""

    report_type: str = Field(..., description="报告类型")
    language: Optional[str] = Field(None, description="筛选语言")
    limit: int = Field(10, ge=1, le=100, description="数量限制")
    format: str = Field("json", description="输出格式")


class ReportResponse(BaseModel):
    """报告响应"""

    report_id: str = Field(..., description="报告 ID")
    report_type: str = Field(..., description="报告类型")
    data: Dict[str, Any] = Field(default_factory=dict, description="报告数据")
    generated_at: datetime = Field(..., description="生成时间")
    download_url: Optional[str] = Field(None, description="下载链接")
