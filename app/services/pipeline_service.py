"""Pipeline 服务

执行完整的数据处理流程：
1. 获取 GitHub Trending 数据
2. 获取仓库详细信息
3. AI 商机分析
4. 生成每日洞察
5. 保存所有数据到 JSON 文件
"""

import time
import json
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from collections import Counter

from app.utils.logger import get_logger
from app.core.file_storage import save_json, get_data_dir
from app.core.pipeline_state import pipeline_state
from app.collectors.github_trending_collector import GitHubTrendingCollector, TrendingRepo
from app.collectors.github_api_collector import GitHubApiCollector
from app.services.ai_analyzer import AIAnalyzer, OpportunityAnalysis, AIAnalyzerError
from app.services.daily_insight_service import DailyInsightService, OpportunityReportItem, DailyInsightError
from app.orchestrator import AgentOrchestrator

logger = get_logger(__name__)


class PipelineError(Exception):
    """Pipeline 异常"""
    pass


class PipelineService:
    """Pipeline 服务类
    
    执行完整的数据处理流程，实现真实数据 + AI 分析。
    """
    
    MAX_REPOS_TO_ANALYZE = 15
    API_DELAY_SECONDS = 0.5
    
    def __init__(self):
        """初始化 Pipeline 服务"""
        self.data_dir = get_data_dir()
        self.github_api_collector = GitHubApiCollector()
        self.ai_analyzer = AIAnalyzer()
        self.insight_service = DailyInsightService()
        self.agent_orchestrator = AgentOrchestrator()
    
    async def run_pipeline(self) -> None:
        """执行完整的数据处理流程"""
        logger.info("Pipeline started")
        
        pipeline_state.start()
        
        try:
            trending_repos = await self._step1_fetch_trending()
            
            repo_details = await self._step2_fetch_repo_details(trending_repos)
            
            opportunities = await self._step3_ai_analysis(trending_repos, repo_details)
            
            daily_insight = await self._step4_generate_insight(trending_repos, opportunities)
            
            await self._step5_save_data(trending_repos, repo_details, opportunities, daily_insight)
            
            # 步骤 6: 执行多Agent分析
            await self._step6_run_agents(trending_repos, opportunities, daily_insight)
            
            pipeline_state.update("完成", 100, "Pipeline 执行完成")
            pipeline_state.complete()
            
            logger.info("Pipeline completed successfully")
            
        except Exception as e:
            pipeline_state.fail(str(e))
            logger.error(f"Pipeline failed: {e}")
            raise
    
    async def _step1_fetch_trending(self) -> List[TrendingRepo]:
        """步骤 1: 获取 GitHub Trending 数据"""
        pipeline_state.update("获取 GitHub Trending", 10, "正在获取 GitHub Trending 数据...")
        logger.info("Step 1: Fetching GitHub trending...")
        
        try:
            collector = GitHubTrendingCollector()
            repos = await collector.fetch_trending(since="daily")
            
            if not repos:
                raise PipelineError("Failed to fetch trending repositories - no data returned")
            
            logger.info(f"Fetched {len(repos)} trending repositories")
            return repos
            
        except Exception as e:
            logger.error(f"Failed to fetch trending: {e}")
            raise
    
    async def _step2_fetch_repo_details(self, trending_repos: List[TrendingRepo]) -> Dict[str, Dict[str, Any]]:
        """步骤 2: 获取仓库详细信息"""
        pipeline_state.update("获取仓库详情", 25, "正在获取仓库详细信息...")
        logger.info("Step 2: Fetching repository details...")
        
        repo_details: Dict[str, Dict[str, Any]] = {}
        
        repos_to_process = trending_repos[:self.MAX_REPOS_TO_ANALYZE]
        
        for i, repo in enumerate(repos_to_process):
            try:
                progress = 25 + int((i / len(repos_to_process)) * 15)
                pipeline_state.update(
                    "获取仓库详情",
                    progress,
                    f"正在获取 {repo.repo_name} 详情..."
                )
                
                owner, name = repo.owner, repo.repo
                details = self.github_api_collector.get_repo_info(owner, name)
                
                if details:
                    repo_details[repo.repo_name] = details
                    logger.debug(f"Fetched details for {repo.repo_name}: {details.get('stars', 0)} stars")
                else:
                    logger.warning(f"Failed to fetch details for {repo.repo_name} - skipping")
                
                time.sleep(self.API_DELAY_SECONDS)
                
            except Exception as e:
                logger.warning(f"Error fetching details for {repo.repo_name}: {e} - skipping")
        
        if not repo_details:
            raise PipelineError("Failed to fetch any repository details from GitHub API")
        
        logger.info(f"Fetched details for {len(repo_details)} repositories")
        return repo_details
    
    async def _step3_ai_analysis(
        self,
        trending_repos: List[TrendingRepo],
        repo_details: Dict[str, Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """步骤 3: AI 商机分析"""
        pipeline_state.update("AI 商机分析", 45, "正在进行 AI 商机分析...")
        logger.info("Step 3: Running AI analysis...")
        
        if not self.ai_analyzer.is_available():
            raise PipelineError(
                "OpenAI API key not configured. Please set OPENAI_API_KEY environment variable."
            )
        
        opportunities: List[Dict[str, Any]] = []
        
        repos_to_analyze = [repo for repo in trending_repos[:self.MAX_REPOS_TO_ANALYZE] if repo.repo_name in repo_details]
        
        if not repos_to_analyze:
            raise PipelineError("No repositories available for AI analysis")
        
        for i, repo in enumerate(repos_to_analyze):
            try:
                progress = 45 + int((i / len(repos_to_analyze)) * 30)
                pipeline_state.update(
                    "AI 商机分析",
                    progress,
                    f"正在分析 {repo.repo_name}..."
                )
                
                details = repo_details.get(repo.repo_name, {})
                
                analysis = self.ai_analyzer.analyze_opportunity(
                    repo_name=repo.repo_name,
                    description=repo.description or details.get("description"),
                    language=repo.language or details.get("language"),
                    stars=details.get("stars", 0),
                    topics=details.get("topics", [])
                )
                
                opportunity = {
                    "repo_name": repo.repo_name,
                    "repo_url": repo.repo_url,
                    "description": repo.description or details.get("description", ""),
                    "language": repo.language or details.get("language", "Unknown"),
                    "stars": details.get("stars", 0),
                    "stars_today": repo.stars_today,
                    "forks": details.get("forks", 0),
                    "topics": details.get("topics", []),
                    "summary": analysis.summary,
                    "target_users": analysis.target_users,
                    "monetization": analysis.monetization,
                    "reason": analysis.reason,
                    "business_potential": analysis.business_potential,
                    "opportunity_score": analysis.opportunity_score,
                }
                
                opportunities.append(opportunity)
                logger.debug(f"Analyzed {repo.repo_name}: score={analysis.opportunity_score}")
                
                time.sleep(self.API_DELAY_SECONDS)
                
            except AIAnalyzerError as e:
                logger.error(f"AI analysis failed for {repo.repo_name}: {e} - skipping")
            except Exception as e:
                logger.error(f"Unexpected error analyzing {repo.repo_name}: {e} - skipping")
        
        if not opportunities:
            raise PipelineError("AI analysis failed for all repositories")
        
        opportunities.sort(key=lambda x: x["opportunity_score"], reverse=True)
        
        logger.info(f"Generated {len(opportunities)} business opportunities")
        return opportunities
    
    async def _step4_generate_insight(
        self,
        trending_repos: List[TrendingRepo],
        opportunities: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """步骤 4: 生成每日洞察"""
        pipeline_state.update("生成每日洞察", 80, "正在生成每日洞察...")
        logger.info("Step 4: Generating daily insight...")
        
        if not self.insight_service.is_available():
            raise PipelineError(
                "OpenAI API key not configured. Please set OPENAI_API_KEY environment variable."
            )
        
        report_items = []
        for opp in opportunities:
            item = OpportunityReportItem(
                repo_name=opp["repo_name"],
                trend_score=opp["stars_today"] / 1000,
                opportunity_score=opp["opportunity_score"],
                business_potential=opp["business_potential"],
                summary=opp["summary"]
            )
            report_items.append(item)
        
        try:
            insight = await self.insight_service.generate_daily_insight(report_items)
        except DailyInsightError as e:
            raise PipelineError(f"Failed to generate daily insight: {e}")
        
        languages = [repo.language or "Unknown" for repo in trending_repos]
        language_counter = Counter(languages)
        top_languages = language_counter.most_common(3)
        
        high_potential_count = sum(1 for opp in opportunities if opp["business_potential"] == "high")
        medium_potential_count = sum(1 for opp in opportunities if opp["business_potential"] == "medium")
        
        top_opportunities = opportunities[:5]
        
        daily_insight = {
            "date": insight.date,
            "summary": insight.summary,
            "total_repos": len(trending_repos),
            "analyzed_repos": len(opportunities),
            "high_potential_count": high_potential_count,
            "medium_potential_count": medium_potential_count,
            "top_languages": [{"language": lang, "count": count} for lang, count in top_languages],
            "top_opportunities": [
                {
                    "repo_name": opp["repo_name"],
                    "opportunity_score": opp["opportunity_score"],
                    "summary": opp["summary"]
                }
                for opp in top_opportunities
            ]
        }
        
        logger.info("Daily insight generated")
        return daily_insight
    
    async def _step5_save_data(
        self,
        trending_repos: List[TrendingRepo],
        repo_details: Dict[str, Dict[str, Any]],
        opportunities: List[Dict[str, Any]],
        daily_insight: Dict[str, Any]
    ) -> None:
        """步骤 5: 保存数据"""
        pipeline_state.update("保存数据", 90, "正在保存数据...")
        logger.info("Step 5: Saving data to files...")
        
        trending_data = [
            {
                "repo_name": repo.repo_name,
                "owner": repo.owner,
                "repo": repo.repo,
                "description": repo.description,
                "language": repo.language,
                "stars_today": repo.stars_today,
                "repo_url": repo.repo_url,
                "stars": repo_details.get(repo.repo_name, {}).get("stars", 0),
                "forks": repo_details.get(repo.repo_name, {}).get("forks", 0),
            }
            for repo in trending_repos
        ]
        
        trending_file = self.data_dir / "trending.json"
        opportunities_file = self.data_dir / "opportunities.json"
        insight_file = self.data_dir / "daily_insight.json"
        repo_details_file = self.data_dir / "repo_details.json"
        
        save_json(str(trending_file), trending_data)
        save_json(str(opportunities_file), opportunities)
        save_json(str(insight_file), daily_insight)
        save_json(str(repo_details_file), repo_details)
        
        logger.info(f"Saved {len(trending_data)} trending repos")
        logger.info(f"Saved {len(opportunities)} opportunities")
        logger.info(f"Saved daily insight for {daily_insight['date']}")
        logger.info("All data saved successfully")
    
    async def _step6_run_agents(self, trending_repos: List[TrendingRepo], opportunities: List[Dict[str, Any]], daily_insight: Dict[str, Any]) -> None:
        """步骤 6: 执行多Agent分析"""
        pipeline_state.update("多Agent分析", 85, "正在执行多Agent分析...")
        logger.info("Step 6: Running multi-agent analysis...")
        
        try:
            # 构建上下文信息
            context = {
                "github_trending": self._format_trending_data(trending_repos),
                "news_data": self._format_news_data(daily_insight),
                "opportunities": opportunities
            }
            
            # 执行多Agent分析
            result = await self.agent_orchestrator.run_agents(context)
            
            # 保存结果到 insight.json
            insight_file = self.data_dir / "insight.json"
            save_json(str(insight_file), result)
            
            logger.info("Multi-agent analysis completed and saved to insight.json")
            
        except Exception as e:
            logger.error(f"Failed to run multi-agent analysis: {e}")
    
    def _format_trending_data(self, trending_repos: List[TrendingRepo]) -> str:
        """格式化趋势数据"""
        data = []
        for repo in trending_repos[:10]:  # 取前10个仓库
            data.append({
                "name": repo.repo_name,
                "url": repo.repo_url,
                "description": repo.description,
                "stars": repo.stars_today,
                "language": repo.language
            })
        return json.dumps(data, ensure_ascii=False)
    
    def _format_news_data(self, daily_insight: Dict[str, Any]) -> str:
        """格式化新闻数据"""
        return daily_insight.get("summary", "")
