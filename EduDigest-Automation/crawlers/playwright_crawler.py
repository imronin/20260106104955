"""
基于 Playwright 的爬虫实现
用于抓取动态网页（JavaScript 渲染）内容
"""
from typing import List, Dict, Any
from datetime import datetime
import asyncio
from playwright.async_api import async_playwright, Browser, Page
from bs4 import BeautifulSoup

from utils import Article, CrawlResult, get_logger


class PlaywrightCrawler:
    """动态网页爬虫"""
    
    def __init__(self, name: str, config: Dict[str, Any]):
        """
        初始化 Playwright 爬虫
        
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
        
        # 爬虫配置
        crawler_config = config.get('crawler', {})
        self.timeout = crawler_config.get('timeout', 30000)
        self.headless = True
    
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
        执行爬取（同步接口）
        
        Returns:
            爬取结果
        """
        self.logger.info(f"开始爬取: {self.name}")
        
        try:
            # 使用 asyncio 运行异步爬虫
            articles = asyncio.run(self._crawl_async())
            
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
    
    async def _crawl_async(self) -> List[Article]:
        """
        异步爬取主逻辑
        
        Returns:
            文章列表
        """
        articles = []
        
        async with async_playwright() as p:
            # 启动浏览器
            browser = await p.chromium.launch(headless=self.headless)
            
            try:
                # 创建页面
                page = await browser.new_page()
                
                # 设置超时
                page.set_default_timeout(self.timeout)
                
                # 访问目标页面
                url = self.source_config.get('url', '')
                if not url:
                    self.logger.warning(f"未配置 URL: {self.name}")
                    return articles
                
                self.logger.info(f"访问页面: {url}")
                await page.goto(url, wait_until='networkidle')
                
                # 等待内容加载
                await self._wait_for_content(page)
                
                # 提取文章列表
                article_links = await self._extract_article_links(page)
                
                self.logger.info(f"找到 {len(article_links)} 篇文章链接")
                
                # 逐个抓取文章详情
                for i, link in enumerate(article_links):
                    try:
                        article = await self._fetch_article(page, link)
                        if article:
                            articles.append(article)
                        
                        # 延迟避免被封
                        await asyncio.sleep(1)
                        
                    except Exception as e:
                        self.logger.error(f"抓取文章失败: {link}, 错误: {e}")
                        continue
                
                # 如果没有找到文章链接，尝试直接提取当前页面的内容
                if not articles:
                    self.logger.info("未找到文章链接，尝试提取当前页面内容")
                    article = await self._extract_current_page(page)
                    if article:
                        articles.append(article)
                
            finally:
                await browser.close()
        
        return articles
    
    async def _wait_for_content(self, page: Page):
        """
        等待页面内容加载
        
        Args:
            page: 页面对象
        """
        # 等待常见的文章列表容器
        selectors = [
            '.article-list',
            '.news-list',
            '.content-list',
            '.article-item',
            '[class*="article"]',
            '[class*="news"]'
        ]
        
        for selector in selectors:
            try:
                await page.wait_for_selector(selector, timeout=5000)
                self.logger.debug(f"找到内容容器: {selector}")
                break
            except:
                continue
    
    async def _extract_article_links(self, page: Page) -> List[str]:
        """
        提取文章链接
        
        Args:
            page: 页面对象
        
        Returns:
            链接列表
        """
        links = []
        
        # 获取页面 HTML
        html_content = await page.content()
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 查找文章链接的常见选择器
        link_selectors = [
            'a[href*="article"]',
            'a[href*="news"]',
            'a[href*="detail"]',
            '.article-title a',
            '.news-title a',
            'h2 a', 'h3 a', 'h4 a'
        ]
        
        for selector in link_selectors:
            found_links = soup.select(selector)
            if found_links:
                for link in found_links:
                    href = link.get('href')
                    if href:
                        # 转换为绝对 URL
                        absolute_url = self._get_absolute_url(href)
                        if absolute_url not in links:
                            links.append(absolute_url)
                
                if links:
                    break
        
        # 限制链接数量
        max_pages = self.source_config.get('max_pages', 10)
        return links[:max_pages]
    
    async def _fetch_article(self, page: Page, url: str) -> Article:
        """
        抓取单篇文章
        
        Args:
            page: 页面对象
            url: 文章 URL
        
        Returns:
            文章对象
        """
        self.logger.debug(f"抓取文章: {url}")
        
        try:
            await page.goto(url, wait_until='networkidle')
            
            # 等待内容加载
            await asyncio.sleep(2)
            
            # 获取页面内容
            html_content = await page.content()
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 解析文章
            return self._parse_article(soup, url)
            
        except Exception as e:
            self.logger.error(f"抓取文章失败: {url}, 错误: {e}")
            return None
    
    async def _extract_current_page(self, page: Page) -> Article:
        """
        提取当前页面的内容（作为单篇文章）
        
        Args:
            page: 页面对象
        
        Returns:
            文章对象
        """
        html_content = await page.content()
        soup = BeautifulSoup(html_content, 'html.parser')
        
        url = page.url
        return self._parse_article(soup, url)
    
    def _parse_article(self, soup: BeautifulSoup, url: str) -> Article:
        """
        解析文章内容
        
        Args:
            soup: BeautifulSoup 对象
            url: 文章 URL
        
        Returns:
            文章对象
        """
        # 提取标题
        title = ""
        title_selectors = ['h1', 'h2', '.title', '#title', '.article-title']
        for selector in title_selectors:
            title_elem = soup.select_one(selector)
            if title_elem:
                title = title_elem.get_text(strip=True)
                break
        
        # 提取内容
        content = ""
        content_selectors = [
            '.article-content',
            '.content',
            '#content',
            'article',
            '.post-content',
            '.entry-content'
        ]
        for selector in content_selectors:
            content_elem = soup.select_one(selector)
            if content_elem:
                # 移除脚本、样式和广告
                for elem in content_elem(['script', 'style', 'nav', 'footer', 'aside']):
                    elem.decompose()
                content = content_elem.get_text(strip=True, separator='\n')
                break
        
        # 提取发布日期
        publish_date = ""
        date_selectors = ['.date', '.publish-date', 'time', '.post-date']
        for selector in date_selectors:
            date_elem = soup.select_one(selector)
            if date_elem:
                publish_date = date_elem.get_text(strip=True)
                break
        
        # 提取作者
        author = ""
        author_selectors = ['.author', '.writer', '.post-author']
        for selector in author_selectors:
            author_elem = soup.select_one(selector)
            if author_elem:
                author = author_elem.get_text(strip=True)
                break
        
        return Article(
            title=title or "未找到标题",
            content=content or "未找到内容",
            url=url,
            source=self.name,
            publish_date=publish_date,
            author=author,
            language="zh"
        )
    
    def _get_absolute_url(self, url: str) -> str:
        """
        将相对 URL 转换为绝对 URL
        
        Args:
            url: URL
        
        Returns:
            绝对 URL
        """
        if url.startswith('http://') or url.startswith('https://'):
            return url
        
        base_url = self.source_config.get('base_url', '')
        if not base_url:
            base_url = self.source_config.get('url', '')
        
        from urllib.parse import urljoin
        return urljoin(base_url, url)


# 针对特定网站的 Playwright 爬虫实现

class PeopleEduCrawler(PlaywrightCrawler):
    """人民网教育频道爬虫"""
    
    def _parse_article(self, soup: BeautifulSoup, url: str) -> Article:
        """解析人民网文章"""
        # 人民网特定的 HTML 结构
        title = soup.select_one('h1')
        if title:
            title = title.get_text(strip=True)
        
        content = soup.select_one('.rm_txt_con, .article-content')
        if content:
            for elem in content(['script', 'style', '.ad']):
                elem.decompose()
            content = content.get_text(strip=True, separator='\n')
        
        publish_date = soup.select_one('.date, .time')
        if publish_date:
            publish_date = publish_date.get_text(strip=True)
        
        return Article(
            title=title or "未找到标题",
            content=content or "未找到内容",
            url=url,
            source="人民网教育频道",
            publish_date=publish_date,
            language="zh"
        )


class TheCrawler(PlaywrightCrawler):
    """Times Higher Education 爬虫"""
    
    def _parse_article(self, soup: BeautifulSoup, url: str) -> Article:
        """解析 THE 文章"""
        title = soup.select_one('h1')
        if title:
            title = title.get_text(strip=True)
        
        content = soup.select_one('.article-body, .content')
        if content:
            for elem in content(['script', 'style', '.ad', 'aside']):
                elem.decompose()
            content = content.get_text(strip=True, separator='\n')
        
        publish_date = soup.select_one('.date, time, .published-date')
        if publish_date:
            publish_date = publish_date.get_text(strip=True)
        
        return Article(
            title=title or "未找到标题",
            content=content or "未找到内容",
            url=url,
            source="Times Higher Education",
            publish_date=publish_date,
            language="en"
        )
