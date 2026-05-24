"""产业意义分析 Agent

解释技术趋势的产业意义和影响。
"""

import json
import logging
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field

from openai import OpenAI
from app.configs.settings import settings
from app.agents import Agent
from app.utils.json_utils import parse_llm_json
from app.utils.logger import get_logger

logger = get_logger(__name__)


class InsightItem(BaseModel):
    """单个洞察项"""
    trend: str = Field(..., description="趋势名称")
    drivers: str = Field(..., description="驱动因素")
    industry_impact: str = Field(..., description="对产业的影响")
    maturity: str = Field(..., description="成熟度: early/growing/mature")


class IntelligenceAnalysisResult(BaseModel):
    """产业意义分析结果"""
    insights: List[InsightItem] = Field(..., description="产业洞察列表")


class IntelligenceAgentConfig(BaseModel):
    """IntelligenceAgent 配置"""
    llm_temperature: float = Field(0.7, description="LLM 温度参数")
    llm_max_tokens: int = Field(1500, description="LLM 最大 token 数")


class IntelligenceAgent(Agent):
    """产业意义分析 Agent
    
    解释技术趋势的产业意义和影响。
    """

    PROMPT_TEMPLATE = """【System】

你是一名产业研究员，擅长解释技术趋势背后的行业意义。

【Task】

基于 Trend Agent 输出的趋势，分析其产业背景。

【要求】

对每个趋势分析：

1 为什么出现（驱动因素）
2 影响哪些行业
3 是否已有商业落地

【输出格式】

{{
"insights": [
{{
"trend": "...",
"drivers": "...",
"industry_impact": "...",
"maturity": "early/growing/mature"
}}
]
}}

# 趋势分析结果
{trend_analysis}

请以完整的 JSON 对象格式输出，确保包含所有必要的字段，格式正确。"""

    DEFAULT_MODEL = "gpt-4o-mini"

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        config: Optional[IntelligenceAgentConfig] = None,
    ) -> None:
        """初始化 IntelligenceAgent"""
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model
        self.base_url = base_url or settings.openai_base_url
        self.config = config or IntelligenceAgentConfig()
        
        if self.api_key:
            client_kwargs = {"api_key": self.api_key}
            if self.base_url:
                client_kwargs["base_url"] = self.base_url
            self.client = OpenAI(**client_kwargs)
            logger.info(f"IntelligenceAgent initialized with model: {self.model}")
        else:
            self.client = None
            logger.error("OpenAI API key not configured")

    async def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行产业意义分析"""
        logger.info("IntelligenceAgent: Starting analysis...")

        if not self.client:
            logger.error("IntelligenceAgent: OpenAI API key not configured")
            return {"insights": []}

        try:
            trend_analysis = context.get("trend_analysis", {})
            logger.info(f"IntelligenceAgent: Processing {len(trend_analysis.get('trends', []))} trends")

            prompt = self.PROMPT_TEMPLATE.format(
                trend_analysis=json.dumps(trend_analysis, ensure_ascii=False)
            )
            
            logger.info("IntelligenceAgent: Calling OpenAI API...")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位专业的产业研究员，擅长分析技术趋势的产业意义。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.config.llm_temperature,
                max_tokens=self.config.llm_max_tokens,
                response_format={"type": "json_object"}
            )

            content = response.choices[0].message.content
            logger.info(f"IntelligenceAgent: Received response ({len(content) if content else 0} chars)")
            
            result = parse_llm_json(content)

            if "insights" not in result:
                result["insights"] = []

            logger.info(f"IntelligenceAgent: Generated {len(result['insights'])} insights")
            for i, insight in enumerate(result.get('insights', []), 1):
                logger.info(f"  Insight {i}: {insight.get('trend', 'Unknown')} (maturity: {insight.get('maturity', 'N/A')})")

            return result

        except Exception as e:
            logger.error(f"IntelligenceAgent: Failed to analyze industry impact: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return {"insights": []}

    def get_name(self) -> str:
        """获取 Agent 名称"""
        return "IntelligenceAgent"
