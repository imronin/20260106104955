"""
基于 Scrapy 的爬虫实现
用于抓取静态网页内容
"""
from typing import List, Dict, Any
from datetime import datetime
import scrapy
from scrapy.crawler import CrawlerProcess
from scrapy.http import Response
from bs4 import BeautifulSoup

from utils import Article, CrawlResult, get_logger


class EducationSpider(scrapy.Spider):
    """教育网站爬虫基类"""
    
    name = 'education_spider'
    
    def __init__(self, start_urls: List[str], keywords: List[str], 
                 time_range: Dict[str, str], **kwargs):
        """
        初始化爬虫
        
        Args:
            start_urls: 起始 URL 列表
            keywords: 关键词列表
            time_range: 时间范围
            **kwargs: 其他参数
        """
        super().__init__(**kwargs)
        self.start_urls = start_urls
        self.keywords = keywords
        self.start_date = time_range.get('start_date')
        self.end_date = time_range.get('end_date')
        self.articles = []
    
    def parse(self, response: Response):
        """
        解析页面
        
        Args:
            response: 响应对象
        """
        # 子类需要实现具体的解析逻辑
        pass
    
    def _is_within_time_range(self, date_str: str) -> bool:
        """检查日期是否在范围内"""
        if not self.start_date or not self.end_date:
            return True
        
        try:
            article_date = datetime.strptime(date_str.split()[0], '%Y-%m-%d')
            start = datetime.strptime(self.start_date, '%Y-%m-%d')
            end = datetime.strptime(self.end_date, '%Y-%m-%d')
            return start <= article_date <= end
        except (ValueError, IndexError):
            return True
    
    def _is_relevant(self, text: str) -> bool:
        """检查文本是否与关键词相关"""
        if not self.keywords:
            return True
        
        text_lower = text.lower()
        for keyword in self.keywords:
            if keyword.lower() in text_lower:
                return True
        return False


class StaticWebCrawler:
    """静态网页爬虫封装类"""
    
    def __init__(self, name: str, config: Dict[str, Any]):
        """
        初始化静态网页爬虫
        
        Args:
            name: 爬虫名称
            config: 配置字典
        """
        self.name = name
        self.config = config
        self.logger = get_logger(f'Crawler.{name}')
        self.source_config = self._get_source_config()
        self.time_range = config.get('time_range', {})
        self.keywords = config.get('keywords', [])
    
    def _get_source_config(self) -> Dict[str, Any]:
        """获取当前数据源配置"""
        data_sources = self.config.get('data_sources', {})
        for source_type, sources in data_sources.items():
            for source in sources:
                if source['name'] == self.name:
                    return source
        return {}
    
    def crawl(self) -> CrawlResult:
        """
        执行爬取
        
        Returns:
            爬取结果
        """
        self.logger.info(f"开始爬取: {self.name}")
        
        try:
            # 构建起始 URL 列表
            start_urls = self._get_start_urls()
            
            if not start_urls:
                self.logger.warning(f"未找到起始 URL: {self.name}")
                return CrawlResult(
                    success=False,
                    source=self.name,
                    url=self.source_config.get('url', ''),
                    articles=[],
                    error_message="未找到起始 URL"
                )
            
            # 创建自定义 Spider
            spider_config = {
                'start_urls': start_urls,
                'keywords': self.keywords,
                'time_range': self.time_range,
                'name': f'{self.name}_spider'
            }
            
            # 运行爬虫
            articles = self._run_spider(spider_config)
            
            self.logger.info(f"爬取完成: {self.name}, 共获取 {len(articles)} 篇文章")
            
            return CrawlResult(
                success=True,
                source=self.name,
                url=self.source_config.get('url', ''),
                articles=articles,
                crawl_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            )
            
        except Exception as e:
            self.logger.error(f"爬取失败: {self.name}, 错误: {e}")
            return CrawlResult(
                success=False,
                source=self.name,
                url=self.source_config.get('url', ''),
                articles=[],
                error_message=str(e)
            )
    
    def _get_start_urls(self) -> List[str]:
        """
        获取起始 URL 列表（子类可以重写）
        
        Returns:
            URL 列表
        """
        # 默认返回配置中的 URL
        url = self.source_config.get('url', '')
        return [url] if url else []
    
    def _run_spider(self, spider_config: Dict[str, Any]) -> List[Article]:
        """
        运行 Scrapy 爬虫
        
        Args:
            spider_config: 爬虫配置
        
        Returns:
            文章列表
        """
        # 这里应该根据具体网站实现爬虫逻辑
        # 为了简化，这里返回空列表
        # 实际使用时，需要针对每个网站编写特定的 Spider
        self.logger.info("静态爬虫框架已就绪，需要针对具体网站实现解析逻辑")
        return []
    
    def _parse_article(self, response: Response) -> Article:
        """
        解析文章页面（子类可以重写）
        
        Args:
            response: 响应对象
        
        Returns:
            文章对象
        """
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 提取标题
        title = ""
        title_tag = soup.find('h1')
        if title_tag:
            title = title_tag.get_text(strip=True)
        
        # 提取内容
        content = ""
        content_div = soup.find('div', class_='content') or soup.find('article')
        if content_div:
            content = content_div.get_text(strip=True, separator='\n')
        
        # 提取日期
        publish_date = ""
        date_tag = soup.find('span', class_='date') or soup.find('time')
        if date_tag:
            publish_date = date_tag.get_text(strip=True)
        
        return Article(
            title=title or "未找到标题",
            content=content or "未找到内容",
            url=response.url,
            source=self.name,
            publish_date=publish_date,
            language="zh"
        )


# 针对特定网站的爬虫实现示例

class MoeCrawler(StaticWebCrawler):
    """教育部官网爬虫"""
    
    def _parse_article(self, response: Response) -> Article:
        """解析教育部文章"""
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 教育部的 HTML 结构可能不同，需要根据实际情况调整
        title = ""
        for tag in ['h1', 'h2', '.title', '#title']:
            title_elem = soup.select_one(tag)
            if title_elem:
                title = title_elem.get_text(strip=True)
                break
        
        content = ""
        content_elem = soup.select_one('.article-content, .content, #content, article')
        if content_elem:
            # 移除脚本和样式
            for script in content_elem(['script', 'style']):
                script.decompose()
            content = content_elem.get_text(strip=True, separator='\n')
        
        publish_date = ""
        date_elem = soup.select_one('.date, .publish-date, time')
        if date_elem:
            publish_date = date_elem.get_text(strip=True)
        
        return Article(
            title=title or "未找到标题",
            content=content or "未找到内容",
            url=response.url,
            source="教育部",
            publish_date=publish_date,
            language="zh"
        )


class NdrcCrawler(StaticWebCrawler):
    """发改委官网爬虫"""
    
    def _parse_article(self, response: Response) -> Article:
        """解析发改委文章"""
        soup = BeautifulSoup(response.text, 'html.parser')
        
        title = soup.select_one('h1, .article-title') or ""
        if title:
            title = title.get_text(strip=True)
        
        content = soup.select_one('.article-content, .content') or ""
        if content:
            content = content.get_text(strip=True, separator='\n')
        
        publish_date = soup.select_one('.date, .publish-date') or ""
        if publish_date:
            publish_date = publish_date.get_text(strip=True)
        
        return Article(
            title=title or "未找到标题",
            content=content or "未找到内容",
            url=response.url,
            source="国家发改委",
            publish_date=publish_date,
            language="zh"
        )
