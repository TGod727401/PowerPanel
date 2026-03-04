# -*- coding: utf-8 -*-
"""
日期时间工具
"""
from datetime import datetime, timedelta
from typing import Optional


def get_current_time() -> datetime:
    """获取当前时间"""
    return datetime.now()


def format_datetime(dt: Optional[datetime], fmt: str = '%Y-%m-%d %H:%M:%S') -> str:
    """格式化日期时间"""
    if dt is None:
        return ''
    return dt.strftime(fmt)


def parse_datetime(dt_str: str, fmt: str = '%Y-%m-%d %H:%M:%S') -> Optional[datetime]:
    """解析日期时间字符串"""
    try:
        return datetime.strptime(dt_str, fmt)
    except (ValueError, TypeError):
        return None


def get_date_range(days: int = 7) -> tuple:
    """获取日期范围"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    return start_date, end_date


def get_week_range() -> tuple:
    """获取本周日期范围"""
    today = datetime.now()
    start_date = today - timedelta(days=today.weekday())
    end_date = start_date + timedelta(days=6)
    return start_date, end_date


def get_month_range() -> tuple:
    """获取本月日期范围"""
    today = datetime.now()
    start_date = today.replace(day=1)
    if today.month == 12:
        end_date = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
    else:
        end_date = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
    return start_date, end_date


def time_diff_seconds(start: datetime, end: datetime) -> int:
    """计算时间差（秒）"""
    return int((end - start).total_seconds())


def time_diff_minutes(start: datetime, end: datetime) -> int:
    """计算时间差（分钟）"""
    return int((end - start).total_seconds() / 60)
