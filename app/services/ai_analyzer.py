"""AI 商机分析服务

使用 OpenAI API 分析 GitHub 项目的商业机会。
"""

import json
from typing import Dict, Any, Optional, List

from openai import OpenAI
from pydantic import BaseModel, Field

from app.utils.logger import get_logger
from app.configs.settings import settings

logger = get_logger(__name__)


class AIAnalyzerError(Exception):
    """AI 分析器异常"""
    pass


class OpportunityAnalysis(BaseModel):
    """商机分析结果模型"""
    summary: str = Field(..., description="商机方向一句话总结")
    target_users: str = Field(..., description="目标用户群体")
    monetization: str = Field(..., description="可变现方式")
    reason: str = Field(..., description="推荐理由")
    business_potential: str = Field(default="medium", description="商业潜力: high/medium/low")
    opportunity_score: float = Field(default=0.5, description="机会评分 0-1")


class AIAnalyzer:
    """AI 商机分析器
    
    使用 OpenAI API 分析 GitHub 项目的商业机会。
    
    Attributes:
        client: OpenAI 客户端
        model: 使用的模型名称
    """
    
    DEFAULT_MODEL = "gpt-4o-mini"
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None
    ) -> None:
        """初始化 AI 分析器

        Args:
            api_key: OpenAI API Key（优先级高于配置文件）
            model: 使用的模型名称
            base_url: API 基础 URL（用于自定义 endpoint）
        """
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model
        self.base_url = base_url or settings.openai_base_url
        
        if not self.api_key:
            logger.error("OpenAI API key not configured - please set OPENAI_API_KEY in .env file")
            self.client = None
        else:
            client_kwargs = {"api_key": self.api_key}
            if self.base_url:
                client_kwargs["base_url"] = self.base_url
            
            self.client = OpenAI(**client_kwargs)
            logger.info(f"AI Analyzer initialized with model: {self.model}, base_url: {self.base_url}")
    
    def analyze_opportunity(
        self,
        repo_name: str,
        description: Optional[str] = None,
        language: Optional[str] = None,
        stars: int = 0,
        topics: Optional[List[str]] = None
    ) -> OpportunityAnalysis:
        """分析单个仓库的商业机会

        Args:
            repo_name: 仓库名称 (owner/repo)
            description: 仓库描述
            language: 主要编程语言
            stars: Star 数量
            topics: 仓库标签

        Returns:
            OpportunityAnalysis 分析结果

        Raises:
            AIAnalyzerError: API 未配置或调用失败
        """
        if not self.client:
            raise AIAnalyzerError(
                f"OpenAI API key not configured. Please set OPENAI_API_KEY in .env file. "
                f"Cannot analyze repo: {repo_name}"
            )
        
        try:
            prompt = self._build_prompt(repo_name, description, language, stars, topics)
            
            logger.debug(f"Calling OpenAI API for {repo_name}")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位经验丰富的商业分析师，擅长从开源项目中发掘商业机会。请用简洁的中文回答。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            result = self._parse_response(content, repo_name, stars)
            
            logger.info(f"AI analysis completed for {repo_name}")
            return result
            
        except Exception as e:
            logger.error(f"AI analysis failed for {repo_name}: {e}")
            raise AIAnalyzerError(f"AI analysis failed for {repo_name}: {e}")
    
    def analyze_batch(
        self,
        repos: List[Dict[str, Any]],
        max_concurrent: int = 5
    ) -> List[OpportunityAnalysis]:
        """批量分析多个仓库

        Args:
            repos: 仓库信息列表
            max_concurrent: 最大并发数（暂未实现并发）

        Returns:
            分析结果列表

        Raises:
            AIAnalyzerError: API 未配置
        """
        if not self.client:
            raise AIAnalyzerError("OpenAI API key not configured. Please set OPENAI_API_KEY in .env file.")
        
        results = []
        
        for i, repo in enumerate(repos):
            logger.info(f"Analyzing repo {i+1}/{len(repos)}: {repo.get('repo_name', 'unknown')}")
            
            analysis = self.analyze_opportunity(
                repo_name=repo.get("repo_name", "unknown/unknown"),
                description=repo.get("description"),
                language=repo.get("language"),
                stars=repo.get("stars", 0),
                topics=repo.get("topics")
            )
            results.append(analysis)
        
        return results
    
    def _build_prompt(
        self,
        repo_name: str,
        description: Optional[str],
        language: Optional[str],
        stars: int,
        topics: Optional[List[str]]
    ) -> str:
        """构建分析 Prompt"""
        topics_str = ", ".join(topics) if topics else "无"
        
        return f"""请分析以下 GitHub 项目的商业机会：

项目名称：{repo_name}
描述：{description or '暂无描述'}
语言：{language or '未知'}
Stars：{stars}
标签：{topics_str}

请以 JSON 格式输出以下内容：
1. summary: 商机方向（一句话，20字以内）
2. target_users: 目标用户群体
3. monetization: 可变现方式
4. reason: 推荐理由
5. business_potential: 商业潜力评估（high/medium/low）
6. opportunity_score: 机会评分（0-1之间的数字）

请确保输出是有效的 JSON 格式。"""
    
    def _parse_response(
        self,
        content: str,
        repo_name: str,
        stars: int
    ) -> OpportunityAnalysis:
        """解析 AI 响应"""
        try:
            data = json.loads(content)
            
            target_users = data.get("target_users", "开发者")
            if isinstance(target_users, list):
                target_users = "、".join(target_users)
            
            monetization = data.get("monetization", "咨询服务")
            if isinstance(monetization, list):
                monetization = "、".join(monetization)
            
            return OpportunityAnalysis(
                summary=data.get("summary", "待分析项目"),
                target_users=target_users,
                monetization=monetization,
                reason=data.get("reason", "项目具有一定关注度"),
                business_potential=data.get("business_potential", "medium"),
                opportunity_score=self._calculate_score(data, stars)
            )
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse AI response for {repo_name}: {e}")
            raise AIAnalyzerError(f"Failed to parse AI response for {repo_name}: {e}")
    
    def _calculate_score(self, data: Dict[str, Any], stars: int) -> float:
        """计算综合机会评分"""
        base_score = data.get("opportunity_score", 0.5)
        
        if isinstance(base_score, (int, float)):
            base_score = float(base_score)
        else:
            base_score = 0.5
        
        potential = data.get("business_potential", "medium")
        potential_bonus = {"high": 0.2, "medium": 0.1, "low": 0.0}.get(potential, 0.1)
        
        stars_bonus = min(stars / 100000, 0.2)
        
        final_score = min(base_score + potential_bonus + stars_bonus, 1.0)
        return round(final_score, 2)
    
    def is_available(self) -> bool:
        """检查 AI 分析器是否可用"""
        return self.client is not None
