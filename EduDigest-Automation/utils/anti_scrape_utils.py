#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
反爬虫工具模块
包含User-Agent轮换、代理管理、智能延迟等反爬虫功能
版本: v2.1.0
更新日期: 2026-01-06
"""

import random
import time
from typing import Dict, List, Optional, Any
from datetime import datetime
import requests


class DateValidator:
    """日期验证器 - 支持多种日期格式"""

    DATE_FORMATS = [
        '%Y-%m-%d',           # 2025-12-01
        '%Y/%m/%d',           # 2025/12/01
        '%Y年%m月%d日',        # 2025年12月1日
        '%Y-%m-%d %H:%M:%S',  # 2025-12-01 12:30:45
        '%Y-%m-%dT%H:%M:%S',  # ISO格式
        '%d %b %Y',           # 01 Dec 2025
        '%Y%m%d',             # 20251201
    ]

    @classmethod
    def parse_date(cls, date_str: str) -> Optional[datetime]:
        """
        解析日期字符串，支持多种格式

        Args:
            date_str: 日期字符串

        Returns:
            datetime对象或None
        """
        if not date_str:
            return None

        # 移除多余的空格
        date_str = date_str.strip()

        for fmt in cls.DATE_FORMATS:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        return None

    @classmethod
    def is_within_range(
        cls,
        date_str: str,
        start_date: str = '2025-12-01',
        end_date: str = '2026-01-06'
    ) -> bool:
        """
        检查日期是否在指定范围内

        Args:
            date_str: 要检查的日期字符串
            start_date: 开始日期（默认：2025-12-01）
            end_date: 结束日期（默认：2026-01-06）

        Returns:
            是否在范围内
        """
        article_date = cls.parse_date(date_str)
        if not article_date:
            return False

        try:
            start = datetime.strptime(start_date, '%Y-%m-%d')
            end = datetime.strptime(end_date, '%Y-%m-%d')
            return start <= article_date <= end
        except ValueError:
            return False


class UserAgentRotator:
    """User-Agent 轮换器"""

    USER_AGENTS = [
        # Chrome
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',

        # Firefox
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 14.2; rv:121.0) Gecko/20100101 Firefox/121.0',

        # Edge
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',

        # Safari (Mac)
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_2) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',

        # Opera
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 OPR/106.0.0.0',
    ]

    @classmethod
    def get_random(cls) -> str:
        """获取随机User-Agent"""
        return random.choice(cls.USER_AGENTS)

    @classmethod
    def get_next(cls) -> str:
        """按顺序获取下一个User-Agent（轮询）"""
        if not hasattr(cls, 'index'):
            cls.index = 0
        ua = cls.USER_AGENTS[cls.index % len(cls.USER_AGENTS)]
        cls.index += 1
        return ua


class HeaderManager:
    """请求头管理器"""

    COMMON_HEADERS = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
        'Accept-Encoding': 'gzip, deflate, br',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
    }

    @classmethod
    def get_headers(cls, **kwargs) -> Dict[str, str]:
        """
        获取完整的请求头

        Args:
            **kwargs: 自定义请求头字段

        Returns:
            请求头字典
        """
        headers = cls.COMMON_HEADERS.copy()
        headers['User-Agent'] = UserAgentRotator.get_random()
        headers.update(kwargs)
        return headers


class SmartDelayManager:
    """智能延迟管理器"""

    def __init__(self, base_delay: float = 2.0, variance: float = 1.0):
        """
        初始化延迟管理器

        Args:
            base_delay: 基础延迟时间（秒）
            variance: 延迟方差（秒）
        """
        self.base_delay = base_delay
        self.variance = variance
        self.last_request_time = 0

    def delay(self, adaptive: bool = True):
        """
        执行延迟

        Args:
            adaptive: 是否自适应延迟（根据请求频率）
        """
        current_time = time.time()

        if adaptive and self.last_request_time > 0:
            # 计算自上次请求的时间间隔
            elapsed = current_time - self.last_request_time

            # 如果间隔小于基础延迟，则额外延迟
            if elapsed < self.base_delay:
                extra_delay = self.base_delay - elapsed + random.uniform(0, self.variance)
                time.sleep(extra_delay)
            else:
                # 添加少量随机延迟
                time.sleep(random.uniform(0, self.variance * 0.5))
        else:
            # 首次请求或非自适应模式
            delay = self.base_delay + random.uniform(0, self.variance)
            time.sleep(delay)

        self.last_request_time = time.time()


class ProxyPool:
    """代理池管理器"""

    def __init__(self, proxy_list: List[str] = None):
        """
        初始化代理池

        Args:
            proxy_list: 代理列表，格式: ["http://ip:port", "https://ip:port"]
        """
        self.proxies = proxy_list or []
        self.current_index = 0
        self.failed_proxies = set()

    def get_proxy(self) -> Optional[Dict[str, str]]:
        """
        获取下一个可用代理

        Returns:
            代理字典或None
        """
        if not self.proxies:
            return None

        # 跳过失败的代理
        attempts = 0
        max_attempts = len(self.proxies)

        while attempts < max_attempts:
            proxy = self.proxies[self.current_index]
            self.current_index = (self.current_index + 1) % len(self.proxies)

            if proxy not in self.failed_proxies:
                return {'http': proxy, 'https': proxy}

            attempts += 1

        return None

    def mark_failed(self, proxy: str):
        """标记代理为失败"""
        self.failed_proxies.add(proxy)

    def reset_failed(self):
        """重置失败标记"""
        self.failed_proxies.clear()


class SessionManager:
    """会话管理器"""

    def __init__(self):
        """初始化会话管理器"""
        self.session = requests.Session()
        self.cookies = {}

    def update_cookies(self, cookies: Dict[str, str]):
        """更新Cookie"""
        self.session.cookies.update(cookies)
        self.cookies.update(cookies)

    def get_cookies(self) -> Dict[str, str]:
        """获取当前Cookie"""
        return dict(self.session.cookies)

    def clear_cookies(self):
        """清除Cookie"""
        self.session.cookies.clear()
        self.cookies.clear()

    def get_session(self) -> requests.Session:
        """获取Session对象"""
        return self.session


class EnhancedRetryManager:
    """增强的重试管理器"""

    def __init__(self,
                 max_retries: int = 3,
                 base_delay: float = 1.0,
                 max_delay: float = 10.0,
                 backoff_factor: float = 2.0):
        """
        初始化重试管理器

        Args:
            max_retries: 最大重试次数
            base_delay: 基础延迟时间
            max_delay: 最大延迟时间
            backoff_factor: 指数退避因子
        """
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.backoff_factor = backoff_factor

    def retry(self, func, *args, **kwargs):
        """
        执行带重试的函数

        Args:
            func: 要执行的函数
            *args: 位置参数
            **kwargs: 关键字参数

        Returns:
            函数返回值

        Raises:
            Exception: 重试失败后抛出原始异常
        """
        last_exception = None

        for attempt in range(self.max_retries):
            try:
                return func(*args, **kwargs)
            except requests.RequestException as e:
                last_exception = e

                # 计算延迟时间（指数退避）
                delay = min(
                    self.base_delay * (self.backoff_factor ** attempt),
                    self.max_delay
                )

                # 添加随机性
                delay += random.uniform(0, delay * 0.1)

                if attempt < self.max_retries - 1:
                    time.sleep(delay)
                    continue
            except Exception as e:
                last_exception = e
                raise

        raise last_exception


class FailedTaskQueue:
    """失败任务队列"""

    def __init__(self, max_retries: int = 3):
        """
        初始化失败队列

        Args:
            max_retries: 最大重试次数
        """
        self.queue: List[Dict[str, Any]] = []
        self.max_retries = max_retries

    def add(self, task: Dict[str, Any], error: Exception):
        """
        添加失败任务

        Args:
            task: 任务信息
            error: 错误信息
        """
        task_data = task.copy()
        task_data['retry_count'] = task_data.get('retry_count', 0) + 1
        task_data['last_error'] = str(error)
        task_data['error_time'] = datetime.now().isoformat()

        self.queue.append(task_data)

    def get_next(self) -> Optional[Dict[str, Any]]:
        """
        获取下一个待重试任务

        Returns:
            任务信息或None
        """
        for i, task in enumerate(self.queue):
            if task['retry_count'] < self.max_retries:
                return self.queue.pop(i)

        return None

    def is_empty(self) -> bool:
        """检查队列是否为空"""
        return len(self.queue) == 0

    def clear(self):
        """清空队列"""
        self.queue.clear()

    def get_stats(self) -> Dict[str, int]:
        """获取队列统计信息"""
        total = len(self.queue)
        retryable = sum(1 for t in self.queue if t['retry_count'] < self.max_retries)
        exhausted = total - retryable

        return {
            'total': total,
            'retryable': retryable,
            'exhausted': exhausted
        }


class DataValidator:
    """数据验证器"""

    REQUIRED_FIELDS = ['title', 'content', 'publish_date', 'source', 'url']

    @classmethod
    def validate_article(cls, article: Dict[str, Any]) -> tuple[bool, List[str]]:
        """
        验证文章数据

        Args:
            article: 文章数据

        Returns:
            (是否有效, 错误列表)
        """
        errors = []

        # 检查必需字段
        for field in cls.REQUIRED_FIELDS:
            if field not in article or not article[field]:
                errors.append(f"缺少必需字段: {field}")

        # 验证标题
        if 'title' in article:
            title = article['title']
            if len(title) < 5:
                errors.append(f"标题过短: {title}")
            if len(title) > 200:
                errors.append(f"标题过长: {title}")

        # 验证内容
        if 'content' in article:
            content = article['content']
            if len(content) < 50:
                errors.append(f"内容过短: {content[:50]}...")

        # 验证日期
        if 'publish_date' in article:
            date_str = article['publish_date']
            if not DateValidator.parse_date(date_str):
                errors.append(f"日期格式无效: {date_str}")

        # 验证URL
        if 'url' in article:
            url = article['url']
            if not url.startswith(('http://', 'https://')):
                errors.append(f"URL格式无效: {url}")

        return len(errors) == 0, errors


class EnhancedLogger:
    """增强的日志记录器"""

    def __init__(self, logger):
        """
        初始化增强日志

        Args:
            logger: 原始logger对象
        """
        self.logger = logger
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'retries': 0,
            'filtered_by_date': 0,
        }

    def log_request(self, url: str, success: bool, retry_count: int = 0):
        """
        记录请求

        Args:
            url: 请求URL
            success: 是否成功
            retry_count: 重试次数
        """
        self.stats['total_requests'] += 1
        if retry_count > 0:
            self.stats['retries'] += retry_count

        if success:
            self.stats['successful_requests'] += 1
            self.logger.info(f"✓ 请求成功: {url}")
        else:
            self.stats['failed_requests'] += 1
            self.logger.warning(f"✗ 请求失败: {url}")

    def log_filtered(self, reason: str, count: int):
        """
        记录过滤信息

        Args:
            reason: 过滤原因
            count: 过滤数量
        """
        if reason == 'date':
            self.stats['filtered_by_date'] += count
            self.logger.info(f"⚠ 日期过滤: {count} 篇")

    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        success_rate = 0
        if self.stats['total_requests'] > 0:
            success_rate = (
                self.stats['successful_requests'] / self.stats['total_requests'] * 100
            )

        return {
            **self.stats,
            'success_rate': f"{success_rate:.2f}%",
        }
