"""商业机会分析 Agent

判断技术趋势中的商业机会。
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


class OpportunityItem(BaseModel):
    """单个商业机会项"""
    trend: str = Field(..., description="趋势名称")
    has_opportunity: bool = Field(..., description="是否有机会")
    idea: str = Field(..., description="机会方向")
    target_users: str = Field(..., description="目标用户")
    monetization: str = Field(..., description="变现方式")
    score: int = Field(..., description="机会评分，0-100")


class OpportunityAnalysisResult(BaseModel):
    """商业机会分析结果"""
    opportunities: List[OpportunityItem] = Field(..., description="商业机会列表")


class OpportunityAgentConfig(BaseModel):
    """OpportunityAgent 配置"""
    llm_temperature: float = Field(0.7, description="LLM 温度参数")
    llm_max_tokens: int = Field(1500, description="LLM 最大 token 数")


class OpportunityAgent(Agent):
    """商业机会分析 Agent
    
    判断技术趋势中的商业机会。
    """

    PROMPT_TEMPLATE = """【System】

你是一名创业顾问和投资分析师，专注发现"可变现机会"。

【Task】

基于趋势和行业分析，判断是否存在商业机会。

【要求】

输出：

1 是否有机会（yes/no）
2 机会方向
3 目标用户
4 变现方式
5 机会评分（0-100）

【输出格式】

{{
"opportunities": [
{{
"trend": "...",
"has_opportunity": true,
"idea": "...",
"target_users": "...",
"monetization": "...",
"score": 85
}}
]
}}

# 趋势分析结果
{trend_analysis}

# 产业意义分析结果
{intelligence_analysis}

请以完整的 JSON 对象格式输出，确保包含所有必要的字段，格式正确。"""

    DEFAULT_MODEL = "gpt-4o-mini"

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        config: Optional[OpportunityAgentConfig] = None,
    ) -> None:
        """初始化 OpportunityAgent"""
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model
        self.base_url = base_url or settings.openai_base_url
        self.config = config or OpportunityAgentConfig()
        
        if self.api_key:
            client_kwargs = {"api_key": self.api_key}
            if self.base_url:
                client_kwargs["base_url"] = self.base_url
            self.client = OpenAI(**client_kwargs)
            logger.info(f"OpportunityAgent initialized with model: {self.model}")
        else:
            self.client = None
            logger.error("OpenAI API key not configured")

    async def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行商业机会分析"""
        logger.info("OpportunityAgent: Starting analysis...")

        if not self.client:
            logger.error("OpportunityAgent: OpenAI API key not configured")
            return {"opportunities": []}

        try:
            trend_analysis = context.get("trend_analysis", {})
            intelligence_analysis = context.get("intelligence_analysis", {})
            
            logger.info(f"OpportunityAgent: Processing {len(trend_analysis.get('trends', []))} trends")
            logger.info(f"OpportunityAgent: Processing {len(intelligence_analysis.get('insights', []))} insights")

            prompt = self.PROMPT_TEMPLATE.format(
                trend_analysis=json.dumps(trend_analysis, ensure_ascii=False),
                intelligence_analysis=json.dumps(intelligence_analysis, ensure_ascii=False)
            )
            
            logger.info("OpportunityAgent: Calling OpenAI API...")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位专业的创业顾问和投资分析师，擅长识别商业机会。"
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
            logger.info(f"OpportunityAgent: Received response ({len(content) if content else 0} chars)")
            
            result = parse_llm_json(content)

            if "opportunities" not in result:
                result["opportunities"] = []

            logger.info(f"OpportunityAgent: Found {len(result['opportunities'])} opportunities")
            for i, opp in enumerate(result.get('opportunities', []), 1):
                logger.info(f"  Opportunity {i}: {opp.get('trend', 'Unknown')} (score: {opp.get('score', 'N/A')})")

            return result

        except Exception as e:
            logger.error(f"OpportunityAgent: Failed to analyze opportunities: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return {"opportunities": []}

    def get_name(self) -> str:
        """获取 Agent 名称"""
        return "OpportunityAgent"
