"""时间工具

时间处理相关工具函数。
"""

from datetime import datetime, timezone
from typing import Optional


def format_datetime(
    dt: datetime,
    format_str: str = "%Y-%m-%d %H:%M:%S"
) -> str:
    """格式化日期时间

    Args:
        dt: 日期时间对象
        format_str: 格式字符串

    Returns:
        格式化后的字符串
    """
    return dt.strftime(format_str)


def parse_datetime(
    date_string: str,
    format_str: str = "%Y-%m-%d %H:%M:%S"
) -> Optional[datetime]:
    """解析日期时间字符串

    Args:
        date_string: 日期时间字符串
        format_str: 格式字符串

    Returns:
        解析后的日期时间对象，解析失败返回 None
    """
    try:
        return datetime.strptime(date_string, format_str)
    except ValueError:
        return None


def utc_now() -> datetime:
    """获取当前 UTC 时间

    Returns:
        UTC 时间
    """
    return datetime.now(timezone.utc)


def days_ago(days: int) -> datetime:
    """获取指定天数前的时间

    Args:
        days: 天数

    Returns:
        指定天数前的 UTC 时间
    """
    from datetime import timedelta
    return utc_now() - timedelta(days=days)
