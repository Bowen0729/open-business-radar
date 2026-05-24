"""Meta Agent

最终决策者，整合所有Agent结果。
"""

import json
import logging
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

from openai import OpenAI
from app.configs.settings import settings
from app.agents import Agent
from app.utils.json_utils import parse_llm_json
from app.utils.logger import get_logger

logger = get_logger(__name__)


class MetaResult(BaseModel):
    """Meta Agent 结果"""
    final_decision: str = Field(..., description="最终决策")
    confidence: str = Field(..., description="置信度: high/medium/low")


class MetaAgentConfig(BaseModel):
    """MetaAgent 配置"""
    llm_temperature: float = Field(0.7, description="LLM 温度参数")
    llm_max_tokens: int = Field(2000, description="LLM 最大 token 数")


class MetaAgent(Agent):
    """Meta Agent
    
    最终决策者，整合所有Agent结果。
    """

    PROMPT_TEMPLATE = """【System】

你是一个决策系统的"最终判断者"，负责整合多个Agent结果。

【Task】

基于所有Agent输出：

判断：

1 哪些趋势最可信
2 哪些机会最值得做
3 是否存在冲突

【输出】

{{
"final_decision": "...",
"confidence": "high/medium/low"
}}

# 趋势分析结果
{trend_analysis}

# 产业意义分析结果
{intelligence_analysis}

# 商业机会分析结果
{opportunity_analysis}

# 风险分析结果
{risk_analysis}

# 报告分析结果
{report_analysis}

请以完整的 JSON 对象格式输出，确保包含所有必要的字段，格式正确。"""

    DEFAULT_MODEL = "gpt-4o-mini"

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        config: Optional[MetaAgentConfig] = None,
    ) -> None:
        """初始化 MetaAgent"""
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model
        self.base_url = base_url or settings.openai_base_url
        self.config = config or MetaAgentConfig()
        
        if self.api_key:
            client_kwargs = {"api_key": self.api_key}
            if self.base_url:
                client_kwargs["base_url"] = self.base_url
            self.client = OpenAI(**client_kwargs)
            logger.info(f"MetaAgent initialized with model: {self.model}")
        else:
            self.client = None
            logger.error("OpenAI API key not configured")

    async def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行最终决策"""
        logger.info("MetaAgent: Starting final decision...")

        if not self.client:
            logger.error("MetaAgent: OpenAI API key not configured")
            return {"final_decision": "", "confidence": "medium"}

        try:
            trend_analysis = context.get("trend_analysis", {})
            intelligence_analysis = context.get("intelligence_analysis", {})
            opportunity_analysis = context.get("opportunity_analysis", {})
            risk_analysis = context.get("risk_analysis", {})
            report_analysis = context.get("report", {})
            
            logger.info(f"MetaAgent: Processing {len(trend_analysis.get('trends', []))} trends")
            logger.info(f"MetaAgent: Processing {len(intelligence_analysis.get('insights', []))} insights")
            logger.info(f"MetaAgent: Processing {len(opportunity_analysis.get('opportunities', []))} opportunities")
            logger.info(f"MetaAgent: Processing {len(risk_analysis.get('risks', []))} risks")

            prompt = self.PROMPT_TEMPLATE.format(
                trend_analysis=json.dumps(trend_analysis, ensure_ascii=False),
                intelligence_analysis=json.dumps(intelligence_analysis, ensure_ascii=False),
                opportunity_analysis=json.dumps(opportunity_analysis, ensure_ascii=False),
                risk_analysis=json.dumps(risk_analysis, ensure_ascii=False),
                report_analysis=json.dumps(report_analysis, ensure_ascii=False)
            )
            
            logger.info("MetaAgent: Calling OpenAI API...")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位专业的决策分析师，擅长整合多个分析结果并做出最终决策。"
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
            logger.info(f"MetaAgent: Received response ({len(content) if content else 0} chars)")
            
            result = parse_llm_json(content)

            if "final_decision" not in result:
                result["final_decision"] = ""
            if "confidence" not in result:
                result["confidence"] = "medium"

            logger.info(f"MetaAgent: Final decision made with confidence: {result['confidence']}")
            logger.info(f"  Decision: {result['final_decision'][:100]}..." if result['final_decision'] else "  Decision: (empty)")

            return result

        except Exception as e:
            logger.error(f"MetaAgent: Failed to make final decision: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return {"final_decision": "", "confidence": "medium"}

    def get_name(self) -> str:
        """获取 Agent 名称"""
        return "MetaAgent"
