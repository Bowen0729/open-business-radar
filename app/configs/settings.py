"""应用配置

使用 Pydantic Settings 管理应用配置。
"""

from typing import Optional
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field
import os

# Clear SSL_CERT_FILE to avoid certificate issues
if "SSL_CERT_FILE" in os.environ:
    del os.environ["SSL_CERT_FILE"]

project_root = Path(__file__).parent.parent.parent


class Settings(BaseSettings):
    """应用配置类"""

    APP_NAME: str = "Open Business Radar"
    DEBUG: bool = False
    DATABASE_URL: str = "sqlite:///./open_business_radar.db"

    GITHUB_TOKEN: Optional[str] = None
    GITHUB_API_BASE_URL: str = "https://api.github.com"

    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"

    API_HOST: str = "127.0.0.1"
    API_PORT: int = 8000

    SCHEDULER_ENABLED: bool = True
    DAILY_TASK_HOUR: int = 2
    DAILY_TASK_MINUTE: int = 0

    WECHAT_WEBHOOK_URL: Optional[str] = None

    # Email Configuration
    SMTP_SERVER: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    FROM_EMAIL: Optional[str] = None
    TO_EMAIL: Optional[str] = None

    model_config = {
        "env_file": str(project_root / ".env"),
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
        "extra": "ignore"
    }

    @property
    def github_token(self) -> Optional[str]:
        return self.GITHUB_TOKEN

    @property
    def openai_api_key(self) -> Optional[str]:
        return self.OPENAI_API_KEY

    @property
    def openai_base_url(self) -> Optional[str]:
        return self.OPENAI_BASE_URL

    @property
    def openai_model(self) -> str:
        return self.OPENAI_MODEL

    @property
    def wechat_webhook_url(self) -> Optional[str]:
        return self.WECHAT_WEBHOOK_URL

    @property
    def smtp_server(self) -> Optional[str]:
        return self.SMTP_SERVER

    @property
    def smtp_port(self) -> int:
        return self.SMTP_PORT

    @property
    def smtp_user(self) -> Optional[str]:
        return self.SMTP_USER

    @property
    def smtp_password(self) -> Optional[str]:
        return self.SMTP_PASSWORD

    @property
    def from_email(self) -> Optional[str]:
        return self.FROM_EMAIL

    @property
    def to_email(self) -> Optional[str]:
        return self.TO_EMAIL


settings = Settings()
