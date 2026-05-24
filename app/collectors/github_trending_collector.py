"""GitHub Trending 数据采集器

使用 Playwright 抓取 GitHub Trending 页面数据。
支持 daily、weekly、monthly 三种时间范围的数据采集。
"""

import logging
import re
from enum import Enum
from typing import Optional

from playwright.async_api import async_playwright, Browser, Page, Error as PlaywrightError
from pydantic import BaseModel, Field, field_validator

logger = logging.getLogger(__name__)


class TrendingSince(str, Enum):
    """Trending 时间范围枚举"""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


class TrendingRepo(BaseModel):
    """GitHub Trending 仓库数据模型"""
    repo_name: str = Field(..., description="仓库全名，格式: owner/repo")
    owner: str = Field(..., description="仓库所有者")
    repo: str = Field(..., description="仓库名称")
    description: Optional[str] = Field(None, description="仓库描述")
    language: Optional[str] = Field(None, description="主要编程语言")
    stars_today: int = Field(0, description="今日新增 Star 数")
    repo_url: str = Field(..., description="仓库完整 URL")

    @field_validator("repo_name")
    @classmethod
    def validate_repo_name(cls, v: str) -> str:
        if "/" not in v:
            raise ValueError(f"Invalid repo_name format: {v}")
        return v

    @field_validator("repo_url")
    @classmethod
    def validate_repo_url(cls, v: str) -> str:
        if not v.startswith("https://github.com/"):
            raise ValueError(f"Invalid repo_url: {v}")
        return v


class TrendingParseError(Exception):
    """Trending 页面解析异常"""
    pass


class TrendingFetchError(Exception):
    """Trending 数据获取异常"""
    pass


class GitHubTrendingCollector:
    """GitHub Trending 数据采集器

    使用 Playwright 无头浏览器抓取 GitHub Trending 页面数据。

    Attributes:
        base_url: GitHub Trending 基础 URL
        timeout: 页面加载超时时间（毫秒）

    Example:
        collector = GitHubTrendingCollector()
        repos = await collector.fetch_trending(since="daily")
        for repo in repos:
            print(f"{repo.repo_name}: {repo.stars_today} stars today")
    """

    BASE_URL = "https://github.com/trending"

    def __init__(
        self,
        base_url: str = BASE_URL,
        timeout: int = 30000,
        headless: bool = True,
        proxy: Optional[dict] = None
    ) -> None:
        """初始化采集器

        Args:
            base_url: GitHub Trending 页面 URL
            timeout: 页面加载超时时间（毫秒）
            headless: 是否使用无头模式
            proxy: 代理配置，例如 {"server": "http://proxy:8080"}

        TODO:
            - 支持自定义 User-Agent
            - 支持请求重试机制
            - 支持分布式采集
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.headless = headless
        self.proxy = proxy

    async def fetch_trending(
        self,
        since: str = "daily",
        language: Optional[str] = None
    ) -> list[TrendingRepo]:
        """获取 trending 仓库列表

        Args:
            since: 时间范围，可选 "daily", "weekly", "monthly"
            language: 编程语言筛选，如 "python", "javascript"

        Returns:
            TrendingRepo 列表

        Raises:
            TrendingFetchError: 数据获取失败时抛出
            TrendingParseError: 页面解析失败时抛出

        Example:
            repos = await collector.fetch_trending(since="weekly", language="python")
        """
        since_value = self._validate_since(since)
        url = self._build_url(language, since_value)

        logger.info("Fetching GitHub trending: url=%s", url)

        browser: Optional[Browser] = None
        try:
            browser = await self._launch_browser()
            page = await browser.new_page()

            await page.goto(url, timeout=self.timeout, wait_until="networkidle")
            await page.wait_for_selector("article.Box-row", timeout=self.timeout)

            repos = await self._parse_trending_page(page)

            logger.info("Fetched %d trending repositories", len(repos))
            return repos

        except PlaywrightError as e:
            logger.error("Playwright error while fetching trending: %s", e)
            raise TrendingFetchError(f"Failed to fetch trending page: {e}") from e
        except Exception as e:
            logger.error("Unexpected error while fetching trending: %s", e)
            raise TrendingFetchError(f"Unexpected error: {e}") from e
        finally:
            if browser:
                await browser.close()

    async def fetch_all_periods(
        self,
        language: Optional[str] = None
    ) -> dict[str, list[TrendingRepo]]:
        """获取所有时间范围的 trending 数据

        Args:
            language: 编程语言筛选

        Returns:
            字典，键为时间范围，值为 TrendingRepo 列表
        """
        result: dict[str, list[TrendingRepo]] = {}

        for since in TrendingSince:
            repos = await self.fetch_trending(since=since.value, language=language)
            result[since.value] = repos

        return result

    def _validate_since(self, since: str) -> TrendingSince:
        """验证时间范围参数

        Args:
            since: 时间范围字符串

        Returns:
            TrendingSince 枚举值

        Raises:
            ValueError: 参数无效时抛出
        """
        try:
            return TrendingSince(since.lower())
        except ValueError:
            valid_values = [s.value for s in TrendingSince]
            raise ValueError(
                f"Invalid 'since' value: {since}. "
                f"Must be one of: {valid_values}"
            )

    def _build_url(
        self,
        language: Optional[str],
        since: TrendingSince
    ) -> str:
        """构建 Trending URL

        Args:
            language: 编程语言
            since: 时间范围枚举

        Returns:
            完整的 URL 字符串
        """
        url = self.base_url
        if language:
            url = f"{url}/{language.lower()}"
        return f"{url}?since={since.value}"

    async def _launch_browser(self) -> Browser:
        """启动浏览器

        Returns:
            Browser 实例
        """
        playwright = await async_playwright().start()

        launch_options = {
            "headless": self.headless,
        }

        if self.proxy:
            launch_options["proxy"] = self.proxy

        return await playwright.chromium.launch(**launch_options)

    async def _parse_trending_page(self, page: Page) -> list[TrendingRepo]:
        """解析 Trending 页面

        Args:
            page: Playwright Page 对象

        Returns:
            TrendingRepo 列表

        Raises:
            TrendingParseError: 解析失败时抛出
        """
        repos: list[TrendingRepo] = []

        articles = await page.query_selector_all("article.Box-row")
        logger.debug("Found %d trending articles", len(articles))

        for index, article in enumerate(articles):
            try:
                repo = await self._parse_repo_item(article, index)
                if repo:
                    repos.append(repo)
            except Exception as e:
                logger.warning(
                    "Failed to parse repo at index %d: %s",
                    index, e
                )
                continue

        return repos

    async def _parse_repo_item(
        self,
        article,
        index: int
    ) -> Optional[TrendingRepo]:
        """解析单个仓库条目

        Args:
            article: 文章元素
            index: 条目索引（用于日志）

        Returns:
            TrendingRepo 对象，解析失败返回 None
        """
        repo_name = await self._extract_repo_name(article)
        if not repo_name:
            logger.warning("Failed to extract repo_name at index %d", index)
            return None

        owner, repo = self._split_repo_name(repo_name)

        description = await self._extract_description(article)
        language = await self._extract_language(article)
        stars_today = await self._extract_stars_today(article)
        repo_url = f"https://github.com/{repo_name}"

        return TrendingRepo(
            repo_name=repo_name,
            owner=owner,
            repo=repo,
            description=description,
            language=language,
            stars_today=stars_today,
            repo_url=repo_url
        )

    async def _extract_repo_name(self, article) -> Optional[str]:
        """提取仓库名称

        Args:
            article: 文章元素

        Returns:
            仓库全名（owner/repo）
        """
        try:
            link = await article.query_selector("h2 a")
            if not link:
                return None

            href = await link.get_attribute("href")
            if not href:
                return None

            return href.strip("/")
        except Exception as e:
            logger.debug("Error extracting repo_name: %s", e)
            return None

    async def _extract_description(self, article) -> Optional[str]:
        """提取仓库描述

        Args:
            article: 文章元素

        Returns:
            描述文本
        """
        try:
            desc_element = await article.query_selector("p.col-9")
            if not desc_element:
                return None

            text = await desc_element.inner_text()
            return text.strip() if text else None
        except Exception:
            return None

    async def _extract_language(self, article) -> Optional[str]:
        """提取编程语言

        Args:
            article: 文章元素

        Returns:
            语言名称
        """
        try:
            lang_element = await article.query_selector(
                "[itemprop='programmingLanguage']"
            )
            if not lang_element:
                return None

            text = await lang_element.inner_text()
            return text.strip() if text else None
        except Exception:
            return None

    async def _extract_stars_today(self, article) -> int:
        """提取今日 Star 数

        Args:
            article: 文章元素

        Returns:
            Star 数量
        """
        try:
            stars_element = await article.query_selector(
                "span.d-inline-block.float-sm-right"
            )
            if not stars_element:
                return 0

            text = await stars_element.inner_text()
            return self._parse_stars_today(text)
        except Exception:
            return 0

    def _split_repo_name(self, repo_name: str) -> tuple[str, str]:
        """拆分仓库名称

        Args:
            repo_name: 仓库全名（owner/repo）

        Returns:
            (owner, repo) 元组
        """
        parts = repo_name.split("/", 1)
        if len(parts) == 2:
            return parts[0], parts[1]
        return repo_name, ""

    def _parse_stars_today(self, text: str) -> int:
        """解析今日 Star 数文本

        Args:
            text: 星数文本，如 "1,234 stars today"

        Returns:
            整数星数
        """
        if not text:
            return 0

        match = re.search(r"([\d,]+)\s*stars?\s*today", text, re.IGNORECASE)
        if match:
            number_str = match.group(1).replace(",", "")
            try:
                return int(number_str)
            except ValueError:
                return 0

        return 0


async def main() -> None:
    """测试入口函数"""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    collector = GitHubTrendingCollector()

    print("\n" + "=" * 60)
    print("Fetching GitHub Trending (daily)...")
    print("=" * 60 + "\n")

    try:
        repos = await collector.fetch_trending(since="daily")

        print(f"\nTotal repositories: {len(repos)}\n")
        print("-" * 60)

        for i, repo in enumerate(repos[:5], 1):
            print(f"\n{i}. {repo.repo_name}")
            print(f"   Owner: {repo.owner}")
            print(f"   Repo: {repo.repo}")
            print(f"   Description: {repo.description or 'N/A'}")
            print(f"   Language: {repo.language or 'N/A'}")
            print(f"   Stars today: {repo.stars_today}")
            print(f"   URL: {repo.repo_url}")

        print("\n" + "-" * 60)
        print(f"\nShowing top 5 of {len(repos)} repositories")

    except TrendingFetchError as e:
        print(f"Error fetching trending: {e}")
    except TrendingParseError as e:
        print(f"Error parsing trending: {e}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
