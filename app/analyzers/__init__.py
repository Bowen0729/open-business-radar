"""数据分析模块

负责趋势分析和商业机会分析。
"""

from .trend_analyzer import (
    TrendAnalyzer,
    TrendAnalyzerConfig,
    RepoMetrics,
    TrendScore,
)
from .opportunity_analyzer import (
    OpportunityAnalyzer,
    OpportunityAnalyzerConfig,
    RepoOpportunityInput,
    OpportunityAnalysis,
    BusinessPotential,
    DifficultyLevel,
    LLMResponseParseError,
)

__all__ = [
    "TrendAnalyzer",
    "TrendAnalyzerConfig",
    "RepoMetrics",
    "TrendScore",
    "OpportunityAnalyzer",
    "OpportunityAnalyzerConfig",
    "RepoOpportunityInput",
    "OpportunityAnalysis",
    "BusinessPotential",
    "DifficultyLevel",
    "LLMResponseParseError",
]
