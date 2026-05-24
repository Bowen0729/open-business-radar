"""GitHub API 数据采集器

使用 GitHub REST API 获取仓库详细数据。
支持 GITHUB_TOKEN 避免限流。
"""

import time
from typing import Dict, Any, Optional

import requests

from app.utils.logger import get_logger
from app.configs.settings import settings

logger = get_logger(__name__)


class GitHubApiCollector:
    """负责通过 GitHub API 获取仓库数据
    
    Attributes:
        api_base_url: GitHub API 基础 URL
        token: GitHub Personal Access Token
        session: requests Session 对象
    """
    
    RATE_LIMIT_THRESHOLD = 10
    
    def __init__(
        self,
        api_base_url: Optional[str] = None,
        token: Optional[str] = None
    ) -> None:
        """初始化 API 采集器

        Args:
            api_base_url: GitHub API 基础 URL
            token: GitHub Personal Access Token（优先级高于配置文件）
        """
        self.api_base_url = api_base_url or settings.GITHUB_API_BASE_URL
        self.token = token or settings.github_token
        self.session = requests.Session()
        
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "open-business-radar/1.0"
        }
        
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
            logger.info("GitHub API initialized with token")
        else:
            logger.warning("GitHub API initialized without token - rate limits may apply")
        
        self.session.headers.update(headers)
    
    def get_repo_info(self, owner: str, repo: str) -> Optional[Dict[str, Any]]:
        """获取仓库基本信息

        Args:
            owner: 仓库所有者
            repo: 仓库名称

        Returns:
            仓库详细信息，失败返回 None
        """
        url = f"{self.api_base_url}/repos/{owner}/{repo}"
        
        try:
            logger.debug(f"Fetching repo info: {owner}/{repo}")
            response = self.session.get(url, timeout=30)
            
            if response.status_code == 404:
                logger.warning(f"Repository not found: {owner}/{repo}")
                return None
            
            if response.status_code == 403:
                logger.error("GitHub API rate limit exceeded")
                return None
            
            response.raise_for_status()
            
            self._check_rate_limit(response)
            
            data = response.json()
            logger.debug(f"Successfully fetched repo info: {owner}/{repo}")
            
            return {
                "owner": owner,
                "repo": repo,
                "full_name": data.get("full_name", f"{owner}/{repo}"),
                "stars": data.get("stargazers_count", 0),
                "forks": data.get("forks_count", 0),
                "open_issues": data.get("open_issues_count", 0),
                "watchers": data.get("watchers_count", 0),
                "language": data.get("language"),
                "description": data.get("description"),
                "created_at": data.get("created_at"),
                "updated_at": data.get("updated_at"),
                "pushed_at": data.get("pushed_at"),
                "topics": data.get("topics", []),
                "license": data.get("license", {}).get("spdx_id") if data.get("license") else None,
                "homepage": data.get("homepage"),
                "html_url": data.get("html_url", f"https://github.com/{owner}/{repo}"),
            }
            
        except requests.exceptions.Timeout:
            logger.error(f"Timeout fetching repo info: {owner}/{repo}")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching repo info {owner}/{repo}: {e}")
            return None
    
    def get_repo_languages(self, owner: str, repo: str) -> Dict[str, int]:
        """获取仓库使用的编程语言

        Args:
            owner: 仓库所有者
            repo: 仓库名称

        Returns:
            语言及其代码字节数的映射
        """
        url = f"{self.api_base_url}/repos/{owner}/{repo}/languages"
        
        try:
            response = self.session.get(url, timeout=30)
            
            if response.status_code == 404:
                return {}
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.warning(f"Error fetching languages for {owner}/{repo}: {e}")
            return {}
    
    def get_repo_readme(self, owner: str, repo: str) -> Optional[str]:
        """获取仓库 README 内容

        Args:
            owner: 仓库所有者
            repo: 仓库名称

        Returns:
            README 内容（解码后的文本）
        """
        url = f"{self.api_base_url}/repos/{owner}/{repo}/readme"
        
        try:
            response = self.session.get(url, timeout=30)
            
            if response.status_code == 404:
                return None
            
            response.raise_for_status()
            
            import base64
            data = response.json()
            content = data.get("content", "")
            return base64.b64decode(content).decode("utf-8")
            
        except Exception as e:
            logger.warning(f"Error fetching README for {owner}/{repo}: {e}")
            return None
    
    def _check_rate_limit(self, response: requests.Response) -> None:
        """检查 API 速率限制

        Args:
            response: API 响应对象
        """
        remaining = response.headers.get("X-RateLimit-Remaining")
        if remaining:
            remaining = int(remaining)
            if remaining < self.RATE_LIMIT_THRESHOLD:
                logger.warning(f"GitHub API rate limit low: {remaining} requests remaining")
    
    def get_rate_limit_status(self) -> Dict[str, Any]:
        """获取当前 API 速率限制状态

        Returns:
            速率限制信息
        """
        url = f"{self.api_base_url}/rate_limit"
        
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching rate limit status: {e}")
            return {}
