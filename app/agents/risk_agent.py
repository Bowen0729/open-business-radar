"""风险分析 Agent

判断技术趋势的风险。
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


class RiskItem(BaseModel):
    """单个风险项"""
    trend: str = Field(..., description="趋势名称")
    is_hype: bool = Field(..., description="是否为短期炒作")
    risk_level: str = Field(..., description="风险级别: high/medium/low")
    reason: str = Field(..., description="风险原因")


class RiskAnalysisResult(BaseModel):
    """风险分析结果"""
    risks: List[RiskItem] = Field(..., description="风险列表")


class RiskAgentConfig(BaseModel):
    """RiskAgent 配置"""
    llm_temperature: float = Field(0.7, description="LLM 温度参数")
    llm_max_tokens: int = Field(1500, description="LLM 最大 token 数")


class RiskAgent(Agent):
    """风险分析 Agent
    
    判断技术趋势的风险。
    """

    PROMPT_TEMPLATE = """【System】

你是一名风险投资分析师，擅长识别泡沫与风险。

【Task】

评估每个趋势的风险。

【要求】

分析：

1 是否为短期炒作
2 是否存在技术瓶颈
3 是否竞争过于激烈

【输出格式】

{{
"risks": [
{{
"trend": "...",
"is_hype": true,
"risk_level": "high/medium/low",
"reason": "..."
}}
]
}}

# 趋势分析结果
{trend_analysis}

# 产业意义分析结果
{intelligence_analysis}

# 商业机会分析结果
{opportunity_analysis}

请以完整的 JSON 对象格式输出，确保包含所有必要的字段，格式正确。"""

    DEFAULT_MODEL = "gpt-4o-mini"

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        config: Optional[RiskAgentConfig] = None,
    ) -> None:
        """初始化 RiskAgent"""
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model
        self.base_url = base_url or settings.openai_base_url
        self.config = config or RiskAgentConfig()
        
        if self.api_key:
            client_kwargs = {"api_key": self.api_key}
            if self.base_url:
                client_kwargs["base_url"] = self.base_url
            self.client = OpenAI(**client_kwargs)
            logger.info(f"RiskAgent initialized with model: {self.model}")
        else:
            self.client = None
            logger.error("OpenAI API key not configured")

    async def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行风险分析"""
        logger.info("RiskAgent: Starting analysis...")

        if not self.client:
            logger.error("RiskAgent: OpenAI API key not configured")
            return {"risks": []}

        try:
            trend_analysis = context.get("trend_analysis", {})
            intelligence_analysis = context.get("intelligence_analysis", {})
            opportunity_analysis = context.get("opportunity_analysis", {})
            
            logger.info(f"RiskAgent: Processing {len(trend_analysis.get('trends', []))} trends")
            logger.info(f"RiskAgent: Processing {len(opportunity_analysis.get('opportunities', []))} opportunities")

            prompt = self.PROMPT_TEMPLATE.format(
                trend_analysis=json.dumps(trend_analysis, ensure_ascii=False),
                intelligence_analysis=json.dumps(intelligence_analysis, ensure_ascii=False),
                opportunity_analysis=json.dumps(opportunity_analysis, ensure_ascii=False)
            )
            
            logger.info("RiskAgent: Calling OpenAI API...")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位专业的风险投资分析师，擅长识别技术趋势的风险。"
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
            logger.info(f"RiskAgent: Received response ({len(content) if content else 0} chars)")
            
            result = parse_llm_json(content)

            if "risks" not in result:
                result["risks"] = []

            logger.info(f"RiskAgent: Identified {len(result['risks'])} risks")
            for i, risk in enumerate(result.get('risks', []), 1):
                logger.info(f"  Risk {i}: {risk.get('trend', 'Unknown')} (level: {risk.get('risk_level', 'N/A')}, hype: {risk.get('is_hype', False)})")

            return result

        except Exception as e:
            logger.error(f"RiskAgent: Failed to analyze risks: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return {"risks": []}

    def get_name(self) -> str:
        """获取 Agent 名称"""
        return "RiskAgent"
