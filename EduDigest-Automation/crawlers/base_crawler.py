"""
基础爬虫类
定义爬虫的通用接口和基础功能
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import time
import random
from pathlib import Path
import json
from bs4 import BeautifulSoup
import requests
from urllib.parse import urljoin, urlparse

from utils import Article, CrawlResult, get_logger


class BaseCrawler(ABC):
    """爬虫基类"""
    
    def __init__(self, name: str, base_url: str, config: Dict[str, Any]):
        """
        初始化爬虫
        
        Args:
            name: 爬虫名称
            base_url: 基础 URL
            config: 配置字典
        """
        self.name = name
        self.base_url = base_url
        self.config = config
        self.logger = get_logger(f'Crawler.{name}')
        self.session = requests.Session()
        self.session.headers.update(self._get_headers())
        
        # 从配置中获取参数
        self.user_agent = config.get('crawler', {}).get('user_agent', '')
        self.request_delay = config.get('crawler', {}).get('request_delay', 2)
        self.max_retries = config.get('crawler', {}).get('max_retries', 3)
        self.timeout = config.get('crawler', {}).get('timeout', 30)
        
        # 时间范围
        self.start_date = config.get('time_range', {}).get('start_date')
        self.end_date = config.get('time_range', {}).get('end_date')
        
        # 关键词
        self.keywords = config.get('keywords', [])
    
    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        return {
            'User-Agent': self.config.get('crawler', {}).get(
                'user_agent',
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            ),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
    
    def _random_delay(self):
        """随机延迟，避免被封"""
        delay = self.request_delay + random.uniform(0, 2)
        time.sleep(delay)
    
    def _is_within_time_range(self, date_str: str) -> bool:
        """
        检查日期是否在指定范围内
        
        Args:
            date_str: 日期字符串
        
        Returns:
            是否在范围内
        """
        if not self.start_date or not self.end_date:
            return True
        
        try:
            article_date = datetime.strptime(date_str.split()[0], '%Y-%m-%d')
            start = datetime.strptime(self.start_date, '%Y-%m-%d')
            end = datetime.strptime(self.end_date, '%Y-%m-%d')
            return start <= article_date <= end
        except (ValueError, IndexError):
            return True  # 如果日期格式无法解析，默认保留
    
    def _is_relevant(self, text: str) -> bool:
        """
        检查文本是否与关键词相关
        
        Args:
            text: 要检查的文本
        
        Returns:
            是否相关
        """
        if not self.keywords:
            return True
        
        text_lower = text.lower()
        for keyword in self.keywords:
            if keyword.lower() in text_lower:
                return True
        return False
    
    def _clean_text(self, text: str) -> str:
        """
        清理文本
        
        Args:
            text: 原始文本
        
        Returns:
            清理后的文本
        """
        if not text:
            return ""
        
        # 移除多余空白
        text = ' '.join(text.split())
        
        # 移除 HTML 标签（如果有的话）
        soup = BeautifulSoup(text, 'html.parser')
        text = soup.get_text()
        
        return text.strip()
    
    def _request_with_retry(self, url: str, method: str = 'GET', 
                           **kwargs) -> Optional[requests.Response]:
        """
        带重试机制的请求
        
        Args:
            url: 请求 URL
            method: 请求方法
            **kwargs: 其他请求参数
        
        Returns:
            响应对象
        """
        for attempt in range(self.max_retries):
            try:
                response = self.session.request(
                    method, url, timeout=self.timeout, **kwargs
                )
                response.raise_for_status()
                return response
            except requests.RequestException as e:
                self.logger.warning(
                    f"请求失败 (尝试 {attempt + 1}/{self.max_retries}): {url}, 错误: {e}"
                )
                if attempt < self.max_retries - 1:
                    time.sleep(self.request_delay * (attempt + 1))
                else:
                    self.logger.error(f"请求最终失败: {url}")
                    return None
    
    @abstractmethod
    def crawl(self) -> CrawlResult:
        """
        执行爬取任务（子类必须实现）
        
        Returns:
            爬取结果
        """
        pass
    
    def save_result(self, result: CrawlResult, output_file: str):
        """
        保存爬取结果
        
        Args:
            result: 爬取结果
            output_file: 输出文件路径
        """
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result.dict(), f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"爬取结果已保存到: {output_path}")
