"""
爬虫管理器
负责调度和管理所有爬虫任务
"""
from typing import List, Dict, Any
from datetime import datetime
import json
from pathlib import Path

from utils import CrawlResult, Article, get_logger, ConfigLoader
from .scrapy_crawler import StaticWebCrawler, MoeCrawler, NdrcCrawler
from .playwright_crawler import PlaywrightCrawler, PeopleEduCrawler, TheCrawler


class CrawlerManager:
    """爬虫管理器"""
    
    def __init__(self, config_loader: ConfigLoader):
        """
        初始化爬虫管理器
        
        Args:
            config_loader: 配置加载器
        """
        self.config_loader = config_loader
        self.config = config_loader.load_settings()
        self.logger = get_logger('CrawlerManager')
        self.crawlers = self._init_crawlers()
    
    def _init_crawlers(self) -> Dict[str, Any]:
        """
        初始化所有爬虫
        
        Returns:
            爬虫字典
        """
        crawlers = {}
        data_sources = self.config.get('data_sources', {})
        
        # 创建国内数据源爬虫
        for source in data_sources.get('domestic', []):
            if not source.get('enabled', True):
                continue
            
            name = source['name']
            crawler_type = source.get('type', 'scrapy')
            
            if crawler_type == 'playwright':
                if name == '人民网教育频道':
                    crawlers[name] = PeopleEduCrawler(name, self.config)
                else:
                    crawlers[name] = PlaywrightCrawler(name, self.config)
            else:
                if name == '教育部':
                    crawlers[name] = MoeCrawler(name, self.config)
                elif name == '国家发改委':
                    crawlers[name] = NdrcCrawler(name, self.config)
                else:
                    crawlers[name] = StaticWebCrawler(name, self.config)
        
        # 创建国际数据源爬虫
        for source in data_sources.get('international', []):
            if not source.get('enabled', True):
                continue
            
            name = source['name']
            crawler_type = source.get('type', 'scrapy')
            
            if crawler_type == 'playwright':
                if name == 'Times Higher Education':
                    crawlers[name] = TheCrawler(name, self.config)
                else:
                    crawlers[name] = PlaywrightCrawler(name, self.config)
            else:
                crawlers[name] = StaticWebCrawler(name, self.config)
        
        self.logger.info(f"已初始化 {len(crawlers)} 个爬虫: {list(crawlers.keys())}")
        return crawlers
    
    def crawl_all(self) -> List[Article]:
        """
        运行所有爬虫
        
        Returns:
            所有爬取到的文章列表
        """
        all_articles = []
        results = []
        
        for name, crawler in self.crawlers.items():
            self.logger.info(f"开始爬取: {name}")
            
            try:
                result = crawler.crawl()
                results.append(result)
                
                if result.success:
                    all_articles.extend(result.articles)
                    self.logger.info(
                        f"{name} 爬取成功，获取 {len(result.articles)} 篇文章"
                    )
                else:
                    self.logger.error(
                        f"{name} 爬取失败: {result.error_message}"
                    )
                
            except Exception as e:
                self.logger.error(f"爬虫执行异常: {name}, 错误: {e}")
                results.append(CrawlResult(
                    success=False,
                    source=name,
                    url="",
                    articles=[],
                    error_message=str(e)
                ))
        
        # 保存原始数据
        self._save_raw_data(results)
        
        # 去重
        all_articles = self._deduplicate_articles(all_articles)
        
        self.logger.info(f"所有爬虫执行完毕，共获取 {len(all_articles)} 篇文章（去重后）")
        
        return all_articles
    
    def crawl_by_source(self, source_name: str) -> List[Article]:
        """
        运行指定数据源的爬虫
        
        Args:
            source_name: 数据源名称
        
        Returns:
            文章列表
        """
        if source_name not in self.crawlers:
            self.logger.error(f"未找到爬虫: {source_name}")
            return []
        
        crawler = self.crawlers[source_name]
        result = crawler.crawl()
        
        if result.success:
            self.logger.info(
                f"{source_name} 爬取成功，获取 {len(result.articles)} 篇文章"
            )
            return result.articles
        else:
            self.logger.error(
                f"{source_name} 爬取失败: {result.error_message}"
            )
            return []
    
    def _deduplicate_articles(self, articles: List[Article]) -> List[Article]:
        """
        去重文章
        
        Args:
            articles: 文章列表
        
        Returns:
            去重后的文章列表
        """
        seen_urls = set()
        unique_articles = []
        
        for article in articles:
            # 使用 URL 作为唯一标识
            if article.url not in seen_urls:
                seen_urls.add(article.url)
                unique_articles.append(article)
        
        return unique_articles
    
    def _save_raw_data(self, results: List[CrawlResult]):
        """
        保存原始爬取数据
        
        Args:
            results: 爬取结果列表
        """
        storage_config = self.config.get('storage', {})
        data_dir = storage_config.get('data_dir', 'data')
        filename = storage_config.get('raw_data_file', 'raw_data.json')
        
        output_path = Path(data_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 准备数据
        data = {
            'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_articles': sum(len(r.articles) for r in results),
            'sources': [r.dict() for r in results]
        }
        
        # 保存到文件
        output_file = output_path / filename
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"原始数据已保存到: {output_file}")
