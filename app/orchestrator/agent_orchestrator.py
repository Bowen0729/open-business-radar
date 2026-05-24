"""Agent Orchestrator

协调多个 Agent 的执行流程。
"""

import json
import logging
from typing import Dict, Any

from app.agents.trend_agent import TrendAgent
from app.agents.intelligence_agent import IntelligenceAgent
from app.agents.opportunity_agent import OpportunityAgent
from app.agents.risk_agent import RiskAgent
from app.agents.report_agent import ReportAgent
from app.agents.meta_agent import MetaAgent
from app.utils.logger import get_logger

logger = get_logger(__name__)


class AgentOrchestrator:
    """Agent Orchestrator
    
    协调多个 Agent 的执行流程，按顺序调用各个 Agent。
    """

    def __init__(self):
        """初始化 Agent Orchestrator"""
        logger.info("=" * 60)
        logger.info("Initializing Agent Orchestrator")
        logger.info("=" * 60)
        
        self.agents = {
            "trend": TrendAgent(),
            "intelligence": IntelligenceAgent(),
            "opportunity": OpportunityAgent(),
            "risk": RiskAgent(),
            "report": ReportAgent(),
            "meta": MetaAgent()
        }
        
        logger.info("All agents initialized successfully")
        logger.info("=" * 60)

    async def run_agents(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """按顺序执行所有 Agent
        
        Args:
            context: 初始上下文信息
            
        Returns:
            最终的分析结果
        """
        logger.info("")
        logger.info("*" * 60)
        logger.info("STARTING AGENT EXECUTION CHAIN")
        logger.info("*" * 60)
        logger.info("")

        # 执行 TrendAgent
        logger.info(">>> [1/6] Running TrendAgent...")
        logger.info("-" * 40)
        trend_result = await self.agents["trend"].run(context)
        context["trend_analysis"] = trend_result
        logger.info(f"TrendAgent completed: {len(trend_result.get('trends', []))} trends identified")
        logger.info("")

        # 执行 IntelligenceAgent
        logger.info(">>> [2/6] Running IntelligenceAgent...")
        logger.info("-" * 40)
        intelligence_result = await self.agents["intelligence"].run(context)
        context["intelligence_analysis"] = intelligence_result
        logger.info(f"IntelligenceAgent completed: {len(intelligence_result.get('insights', []))} insights generated")
        logger.info("")

        # 执行 OpportunityAgent
        logger.info(">>> [3/6] Running OpportunityAgent...")
        logger.info("-" * 40)
        opportunity_result = await self.agents["opportunity"].run(context)
        context["opportunity_analysis"] = opportunity_result
        logger.info(f"OpportunityAgent completed: {len(opportunity_result.get('opportunities', []))} opportunities found")
        logger.info("")

        # 执行 RiskAgent
        logger.info(">>> [4/6] Running RiskAgent...")
        logger.info("-" * 40)
        risk_result = await self.agents["risk"].run(context)
        context["risk_analysis"] = risk_result
        logger.info(f"RiskAgent completed: {len(risk_result.get('risks', []))} risks identified")
        logger.info("")

        # 执行 ReportAgent
        logger.info(">>> [5/6] Running ReportAgent...")
        logger.info("-" * 40)
        report_result = await self.agents["report"].run(context)
        context["report"] = report_result
        logger.info("ReportAgent completed: report generated")
        logger.info("")

        # 执行 MetaAgent
        logger.info(">>> [6/6] Running MetaAgent...")
        logger.info("-" * 40)
        meta_result = await self.agents["meta"].run(context)
        context["meta"] = meta_result
        logger.info(f"MetaAgent completed: confidence={meta_result.get('confidence')}")
        logger.info("")

        # 构建最终结果
        final_result = {
            "trend_analysis": trend_result,
            "intelligence_analysis": intelligence_result,
            "opportunity_analysis": opportunity_result,
            "risk_analysis": risk_result,
            "report": report_result,
            "meta": meta_result
        }

        logger.info("*" * 60)
        logger.info("ALL AGENTS COMPLETED SUCCESSFULLY")
        logger.info("*" * 60)
        logger.info("")
        
        return final_result

    def get_agent_status(self) -> Dict[str, bool]:
        """获取所有 Agent 的状态
        
        Returns:
            各个 Agent 的可用状态
        """
        status = {}
        for name, agent in self.agents.items():
            status[name] = hasattr(agent, "client") and agent.client is not None
        return status
