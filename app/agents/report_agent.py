"""报告生成 Agent

整合所有分析结果生成最终报告。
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


class ReportResult(BaseModel):
    """报告生成结果"""
    summary: str = Field(..., description="报告摘要")
    top_trends: List[str] = Field(..., description="今日最重要趋势")
    top_opportunities: List[str] = Field(..., description="最值得关注机会")
    risks: str = Field(..., description="风险提示")
    recommendation: str = Field(..., description="行动建议")


class ReportAgentConfig(BaseModel):
    """ReportAgent 配置"""
    llm_temperature: float = Field(0.7, description="LLM 温度参数")
    llm_max_tokens: int = Field(3000, description="LLM 最大 token 数")


class ReportAgent(Agent):
    """报告生成 Agent
    
    整合所有分析结果生成最终报告。
    """

    PROMPT_TEMPLATE = """【System】

你是一名高级分析师，请整合所有信息生成最终报告。

【Task】

基于：

趋势分析

行业分析

商机分析

风险分析

输出一份"可决策报告"。

【要求】

输出：

1 今日最重要趋势
2 最值得关注机会
3 风险提示
4 行动建议

【输出格式】

{{
"summary": "...",
"top_trends": [...],
"top_opportunities": [...],
"risks": "...",
"recommendation": "..."
}}

# 趋势分析结果
{trend_analysis}

# 产业意义分析结果
{intelligence_analysis}

# 商业机会分析结果
{opportunity_analysis}

# 风险分析结果
{risk_analysis}

请以完整的 JSON 对象格式输出，确保包含所有必要的字段，格式正确。"""

    DEFAULT_MODEL = "gpt-4o-mini"

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        config: Optional[ReportAgentConfig] = None,
    ) -> None:
        """初始化 ReportAgent"""
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model
        self.base_url = base_url or settings.openai_base_url
        self.config = config or ReportAgentConfig()
        
        if self.api_key:
            client_kwargs = {"api_key": self.api_key}
            if self.base_url:
                client_kwargs["base_url"] = self.base_url
            self.client = OpenAI(**client_kwargs)
            logger.info(f"ReportAgent initialized with model: {self.model}")
        else:
            self.client = None
            logger.error("OpenAI API key not configured")

    async def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行报告生成"""
        logger.info("ReportAgent: Starting report generation...")

        if not self.client:
            logger.error("ReportAgent: OpenAI API key not configured")
            return {"summary": "", "top_trends": [], "top_opportunities": [], "risks": "", "recommendation": ""}

        try:
            trend_analysis = context.get("trend_analysis", {})
            intelligence_analysis = context.get("intelligence_analysis", {})
            opportunity_analysis = context.get("opportunity_analysis", {})
            risk_analysis = context.get("risk_analysis", {})
            
            logger.info(f"ReportAgent: Processing {len(trend_analysis.get('trends', []))} trends")
            logger.info(f"ReportAgent: Processing {len(intelligence_analysis.get('insights', []))} insights")
            logger.info(f"ReportAgent: Processing {len(opportunity_analysis.get('opportunities', []))} opportunities")
            logger.info(f"ReportAgent: Processing {len(risk_analysis.get('risks', []))} risks")

            prompt = self.PROMPT_TEMPLATE.format(
                trend_analysis=json.dumps(trend_analysis, ensure_ascii=False),
                intelligence_analysis=json.dumps(intelligence_analysis, ensure_ascii=False),
                opportunity_analysis=json.dumps(opportunity_analysis, ensure_ascii=False),
                risk_analysis=json.dumps(risk_analysis, ensure_ascii=False)
            )
            
            logger.info("ReportAgent: Calling OpenAI API...")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位专业的技术分析师，擅长撰写详细的技术趋势分析报告。"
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
            logger.info(f"ReportAgent: Received response ({len(content) if content else 0} chars)")
            
            result = parse_llm_json(content)

            if "summary" not in result:
                result["summary"] = ""
            if "top_trends" not in result:
                result["top_trends"] = []
            if "top_opportunities" not in result:
                result["top_opportunities"] = []
            if "risks" not in result:
                result["risks"] = ""
            if "recommendation" not in result:
                result["recommendation"] = ""

            logger.info("ReportAgent: Report generated successfully")
            logger.info(f"  Summary: {result['summary'][:100]}..." if result['summary'] else "  Summary: (empty)")
            logger.info(f"  Top trends: {len(result['top_trends'])} items")
            logger.info(f"  Top opportunities: {len(result['top_opportunities'])} items")

            return result

        except Exception as e:
            logger.error(f"ReportAgent: Failed to generate report: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return {"summary": "", "top_trends": [], "top_opportunities": [], "risks": "", "recommendation": ""}

    def get_name(self) -> str:
        """获取 Agent 名称"""
        return "ReportAgent"
