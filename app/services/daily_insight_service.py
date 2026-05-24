"""每日趋势总结服务

根据当天的 GitHub 趋势数据和分析结果，生成一段 AI 总结，
用于展示"今天最值得关注的技术趋势和商业机会"。
"""

import logging
from datetime import datetime, timezone
from typing import List, Optional
from collections import Counter

from openai import OpenAI
from pydantic import BaseModel, Field

from app.configs.settings import settings

logger = logging.getLogger(__name__)


class DailyInsightError(Exception):
    """每日洞察服务异常"""
    pass


class OpportunityReportItem(BaseModel):
    """商机报告项

    用于生成每日洞察的输入数据。
    """

    repo_name: str = Field(..., description="仓库名称")
    trend_score: float = Field(..., description="趋势评分")
    opportunity_score: float = Field(..., description="机会评分")
    business_potential: str = Field(..., description="商业潜力")
    summary: str = Field(..., description="仓库摘要")


class DailyInsight(BaseModel):
    """每日洞察

    包含日期和 AI 生成的总结。
    """

    date: str = Field(..., description="日期，格式: YYYY-MM-DD")
    summary: str = Field(..., description="每日趋势和商业机会总结")

    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "date": self.date,
            "summary": self.summary
        }


class DailyInsightServiceConfig(BaseModel):
    """每日洞察服务配置"""

    llm_temperature: float = Field(0.7, description="LLM 温度参数")
    llm_max_tokens: int = Field(500, description="LLM 最大 token 数")
    max_items: int = Field(10, description="使用的最大项目数")
    summary_min_length: int = Field(100, description="摘要最小长度")
    summary_max_length: int = Field(300, description="摘要最大长度")


class DailyInsightService:
    """每日洞察服务

    根据 GitHub 趋势数据和分析结果，生成每日技术趋势和商业机会总结。
    使用 OpenAI API 生成洞察。
    """

    INSIGHT_PROMPT_TEMPLATE = """你是一名技术趋势分析师，请根据以下开源项目数据，总结今日技术趋势和商业机会。

# 项目数据
{project_data}

# 总结要求
1. 长度控制在 150-250 字
2. 内容包括：
   - 今日最热技术方向
   - 明显的增长趋势
   - 潜在商业机会
   - 一句总结性判断
3. 语言简洁专业，突出重点
4. 不要包含无关信息

请直接输出总结内容，不需要任何引言或开场白。"""

    DEFAULT_MODEL = "gpt-4o-mini"

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        config: Optional[DailyInsightServiceConfig] = None,
    ) -> None:
        """初始化每日洞察服务

        Args:
            api_key: OpenAI API Key
            model: 使用的模型名称
            base_url: API 基础 URL
            config: 服务配置
        """
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model
        self.base_url = base_url or settings.openai_base_url
        self.config = config or DailyInsightServiceConfig()
        
        if self.api_key:
            client_kwargs = {"api_key": self.api_key}
            if self.base_url:
                client_kwargs["base_url"] = self.base_url
            self.client = OpenAI(**client_kwargs)
            logger.info(f"DailyInsightService initialized with model: {self.model}, base_url: {self.base_url}")
        else:
            self.client = None
            logger.error("OpenAI API key not configured - please set OPENAI_API_KEY in .env file")

    async def generate_daily_insight(
        self,
        opportunities: List[OpportunityReportItem]
    ) -> DailyInsight:
        """生成每日洞察

        Args:
            opportunities: 商机报告项列表

        Returns:
            DailyInsight 每日洞察

        Raises:
            DailyInsightError: API 未配置或调用失败
        """
        logger.info("Generating daily insight")

        if not opportunities:
            raise DailyInsightError("No opportunities provided for insight generation")

        if not self.client:
            raise DailyInsightError(
                "OpenAI API key not configured. Please set OPENAI_API_KEY in .env file."
            )

        sorted_opportunities = sorted(
            opportunities,
            key=lambda x: x.opportunity_score,
            reverse=True
        )
        top_opportunities = sorted_opportunities[:self.config.max_items]

        logger.info(
            "Using top %d opportunities for insight generation",
            len(top_opportunities)
        )

        try:
            insight = await self._generate_with_ai(top_opportunities)
            logger.info("Daily insight generated successfully")
            return insight

        except Exception as e:
            logger.error("Failed to generate insight: %s", e)
            raise DailyInsightError(f"Failed to generate insight: {e}")

    async def _generate_with_ai(
        self,
        opportunities: List[OpportunityReportItem]
    ) -> DailyInsight:
        """使用 AI 生成每日洞察

        Args:
            opportunities: 商机报告项列表

        Returns:
            DailyInsight 每日洞察
        """
        logger.debug("Generating insight with AI")

        project_data = self._format_project_data(opportunities)
        prompt = self.INSIGHT_PROMPT_TEMPLATE.format(project_data=project_data)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一名经验丰富的技术趋势分析师，擅长从开源项目中发现技术趋势和商业机会。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.config.llm_temperature,
                max_tokens=self.config.llm_max_tokens
            )

            summary = response.choices[0].message.content
            summary = self._clean_summary(summary)
            
            logger.debug("AI generated summary: %s", summary[:100] + "..." if len(summary) > 100 else summary)

            return DailyInsight(
                date=datetime.now().strftime("%Y-%m-%d"),
                summary=summary
            )

        except Exception as e:
            logger.error("AI generation failed: %s", e)
            raise

    def _format_project_data(self, opportunities: List[OpportunityReportItem]) -> str:
        """格式化项目数据

        Args:
            opportunities: 商机报告项列表

        Returns:
            格式化后的项目数据
        """
        lines = []
        for i, item in enumerate(opportunities, 1):
            lines.extend([
                f"{i}. {item.repo_name}",
                f"   趋势评分: {item.trend_score:.1f}",
                f"   机会评分: {item.opportunity_score:.1f}",
                f"   商业潜力: {item.business_potential}",
                f"   摘要: {item.summary}",
                ""
            ])
        return "\n".join(lines)

    def _clean_summary(self, summary: str) -> str:
        """清理 AI 生成的摘要

        Args:
            summary: AI 生成的摘要

        Returns:
            清理后的摘要
        """
        summary = " ".join(summary.split())

        if len(summary) > self.config.summary_max_length:
            summary = summary[:self.config.summary_max_length]
            last_period = summary.rfind("。")
            if last_period != -1:
                summary = summary[:last_period + 1]

        if len(summary) < self.config.summary_min_length:
            summary += " 整体来看，这些项目展现了技术领域的创新活力和商业潜力。"

        return summary

    def is_available(self) -> bool:
        """检查 AI 服务是否可用"""
        return self.client is not None
