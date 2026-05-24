"""趋势分析 Agent

分析 GitHub Trending 和新闻，识别技术趋势。
"""

import json
import logging
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

from openai import OpenAI
from app.configs.settings import settings
from app.agents import Agent
from app.utils.json_utils import parse_llm_json
from app.utils.logger import get_logger

logger = get_logger(__name__)


class TrendItem(BaseModel):
    """单个趋势项"""
    name: str = Field(..., description="趋势名称（方向，不是具体项目）")
    description: str = Field(..., description="趋势说明")
    strength: str = Field(..., description="趋势强度: high / medium / low")
    source: str = Field(..., description="趋势来源: github / news / both")


class TrendAnalysisResult(BaseModel):
    """趋势分析结果"""
    trends: List[TrendItem] = Field(..., description="识别的技术趋势列表")


class TrendAgentConfig(BaseModel):
    """TrendAgent 配置"""
    llm_temperature: float = Field(0.7, description="LLM 温度参数")
    llm_max_tokens: int = Field(1000, description="LLM 最大 token 数")


class TrendAgent(Agent):
    """趋势分析 Agent
    
    分析 GitHub Trending 和新闻，识别技术趋势。
    """

    PROMPT_TEMPLATE = """【System】

你是一名顶级技术趋势分析师，擅长从海量信息中识别"正在形成的趋势"。

你关注的不是单个项目，而是"方向"。

【Task】

请基于以下数据：

1 GitHub Trending 项目
2 行业新闻

识别当前最重要的技术趋势。

【要求】

输出：

1 Top 3 趋势（方向，不是具体项目）
2 每个趋势的说明
3 趋势强度（high / medium / low）
4 趋势来源（GitHub / News / Both）

【输出格式】

{{
"trends": [
{{
"name": "...",
"description": "...",
"strength": "high",
"source": "github/news/both"
}}
]
}}

# GitHub Trending 数据
{github_trending}

# 新闻数据
{news_data}

请以完整的 JSON 对象格式输出，确保包含所有必要的字段，格式正确。"""

    DEFAULT_MODEL = "gpt-4o-mini"

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        config: Optional[TrendAgentConfig] = None,
    ) -> None:
        """初始化 TrendAgent"""
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model
        self.base_url = base_url or settings.openai_base_url
        self.config = config or TrendAgentConfig()
        
        if self.api_key:
            client_kwargs = {"api_key": self.api_key}
            if self.base_url:
                client_kwargs["base_url"] = self.base_url
            self.client = OpenAI(**client_kwargs)
            logger.info(f"TrendAgent initialized with model: {self.model}")
        else:
            self.client = None
            logger.error("OpenAI API key not configured")

    async def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行趋势分析"""
        logger.info("TrendAgent: Starting analysis...")
        logger.info(f"TrendAgent: Using model: {self.model}")

        if not self.client:
            logger.error("TrendAgent: OpenAI API key not configured")
            return {"trends": []}

        try:
            github_trending = context.get("github_trending", "")
            news_data = context.get("news_data", "")
            
            logger.info(f"TrendAgent: GitHub data length: {len(github_trending)} chars")
            logger.info(f"TrendAgent: News data length: {len(news_data)} chars")

            prompt = self.PROMPT_TEMPLATE.format(
                github_trending=github_trending,
                news_data=news_data
            )
            
            logger.info("TrendAgent: Calling OpenAI API...")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位专业的技术趋势分析师，擅长从GitHub Trending和新闻中识别技术趋势。"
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
            logger.info(f"TrendAgent: Received response ({len(content) if content else 0} chars)")
            logger.debug(f"TrendAgent: Response preview: {content[:200] if content else 'empty'}...")
            
            result = parse_llm_json(content)

            if "trends" not in result:
                result["trends"] = []

            logger.info(f"TrendAgent: Identified {len(result['trends'])} trends")
            for i, trend in enumerate(result.get('trends', []), 1):
                logger.info(f"  Trend {i}: {trend.get('name', 'Unknown')} (strength: {trend.get('strength', 'N/A')})")
            
            return result

        except Exception as e:
            logger.error(f"TrendAgent: Failed to analyze trends: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return {"trends": []}

    def get_name(self) -> str:
        """获取 Agent 名称"""
        return "TrendAgent"
