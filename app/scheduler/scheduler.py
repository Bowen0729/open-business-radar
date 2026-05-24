"""任务调度器

管理定时任务的调度和执行。
"""

import asyncio
from typing import Callable, Any
from datetime import datetime, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.utils.logger import get_logger
from app.core.pipeline_state import pipeline_state
from app.collectors.github_trending_collector import GitHubTrendingCollector
from app.services.scheduler_tasks import run_intelligence_task

logger = get_logger(__name__)


class TaskScheduler:
    """负责任务调度和管理"""

    def __init__(self) -> None:
        """初始化任务调度器"""
        self.scheduler = AsyncIOScheduler()
        self._tasks: dict[str, Any] = {}

    def start(self) -> None:
        """启动调度器"""
        self.scheduler.start()
        logger.info("Task scheduler started")

    def shutdown(self) -> None:
        """关闭调度器"""
        self.scheduler.shutdown()
        logger.info("Task scheduler shutdown")

    def add_daily_task(
        self,
        task_id: str,
        func: Callable,
        hour: int = 0,
        minute: int = 0,
        **kwargs: Any
    ) -> None:
        """添加每日定时任务

        Args:
            task_id: 任务唯一标识
            func: 任务函数
            hour: 执行小时（0-23）
            minute: 执行分钟（0-59）
            **kwargs: 传递给任务函数的参数
        """
        trigger = CronTrigger(hour=hour, minute=minute)

        self.scheduler.add_job(
            func=func,
            trigger=trigger,
            id=task_id,
            replace_existing=True,
            kwargs=kwargs
        )

        self._tasks[task_id] = {
            "func": func,
            "trigger": trigger,
            "kwargs": kwargs
        }

        logger.info(f"Added daily task '{task_id}' at {hour:02d}:{minute:02d}")

    def remove_task(self, task_id: str) -> bool:
        """移除定时任务

        Args:
            task_id: 任务标识

        Returns:
            是否成功移除
        """
        try:
            self.scheduler.remove_job(task_id)
            self._tasks.pop(task_id, None)
            logger.info(f"Removed task '{task_id}'")
            return True
        except Exception as e:
            logger.error(f"Failed to remove task '{task_id}': {e}")
            return False

    def get_scheduled_tasks(self) -> list[dict[str, Any]]:
        """获取所有已调度任务

        Returns:
            任务信息列表
        """
        jobs = self.scheduler.get_jobs()
        return [
            {
                "id": job.id,
                "next_run_time": job.next_run_time,
                "trigger": str(job.trigger)
            }
            for job in jobs
        ]


async def run_daily_tasks() -> None:
    """执行每日任务

    包括：
    - 抓取 GitHub trending
    - 更新仓库数据
    - 运行趋势分析
    - 生成商业机会
    """
    logger.info("Starting daily tasks...")
    
    pipeline_state.start()
    
    try:
        # 步骤 1: 抓取 GitHub trending (进度 10%)
        pipeline_state.update("抓取 GitHub Trending", 10, "正在获取 GitHub Trending 数据...")
        logger.info("Fetching GitHub trending...")
        
        collector = GitHubTrendingCollector()
        trending_repos = await collector.fetch_trending(since="daily")
        logger.info(f"Fetched {len(trending_repos)} trending repositories")

        # 步骤 2: 更新仓库数据 (进度 30%)
        pipeline_state.update("更新仓库数据", 30, "正在更新仓库详细信息...")
        logger.info("Updating repository data...")
        
        # TODO: 实现仓库数据更新逻辑
        # 例如：调用 GitHub API 获取详细信息，存储到数据库
        await asyncio.sleep(0.5)

        # 步骤 3: 运行趋势分析 (进度 50%)
        pipeline_state.update("运行趋势分析", 50, "正在分析技术趋势...")
        logger.info("Running trend analysis...")
        
        # TODO: 实现趋势分析逻辑
        # 例如：分析 star 增长趋势、语言分布等
        await asyncio.sleep(0.5)

        # 步骤 4: AI 分析 (进度 80%)
        pipeline_state.update("AI 商机分析", 80, "正在使用 AI 分析商业机会...")
        logger.info("Generating business opportunities...")
        
        # TODO: 实现 AI 分析逻辑
        # 例如：调用 OpenAI API 分析商业机会
        await asyncio.sleep(0.5)

        # 步骤 5: 生成报告 (进度 100%)
        pipeline_state.update("生成报告", 100, "正在生成分析报告...")
        logger.info("Generating reports...")
        
        # TODO: 实现报告生成逻辑
        # 例如：生成 JSON/HTML 报告，发送通知
        await asyncio.sleep(0.5)

        pipeline_state.complete()
        
        logger.info("Daily tasks completed successfully")

    except Exception as e:
        pipeline_state.fail(str(e))
        logger.error(f"Daily tasks failed: {e}")
        raise


def init_scheduler() -> TaskScheduler:
    """初始化并配置调度器

    Returns:
        配置好的任务调度器
    """
    scheduler = TaskScheduler()

    # 每日同步任务（凌晨2点）
    scheduler.add_daily_task(
        task_id="daily_sync",
        func=run_daily_tasks,
        hour=2,
        minute=0
    )
    
    # 每日情报任务（早上7点）
    scheduler.add_daily_task(
        task_id="daily_intelligence",
        func=run_intelligence_task,
        hour=7,
        minute=0
    )

    return scheduler
