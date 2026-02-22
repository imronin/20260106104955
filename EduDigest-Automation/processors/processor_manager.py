"""
处理器管理器
负责管理内容处理流程
"""
from typing import List
from pathlib import Path
import json

from utils import Article, ReportData, get_logger, ConfigLoader
from .content_processor import ContentProcessor
from .glm_client import GLMClient


class ProcessorManager:
    """处理器管理器"""
    
    def __init__(self, config_loader: ConfigLoader):
        """
        初始化处理器管理器
        
        Args:
            config_loader: 配置加载器
        """
        self.config_loader = config_loader
        self.config = config_loader.load_settings()
        self.logger = get_logger('ProcessorManager')
        
        # 初始化 GLM 客户端
        ai_config = self.config_loader.get_ai_config()
        self.glm_client = GLMClient(
            api_key=ai_config.get('api_key', ''),
            base_url=ai_config.get('base_url', 'https://open.bigmodel.cn/api/paas/v4'),
            model=ai_config.get('model', 'glm-4'),
            temperature=ai_config.get('temperature', 0.3),
            max_tokens=ai_config.get('max_tokens', 2000),
            timeout=ai_config.get('timeout', 60)
        )
        
        # 初始化内容处理器
        self.content_processor = ContentProcessor(
            config_loader, 
            self.glm_client
        )
    
    def process_from_articles(self, articles: List[Article]) -> ReportData:
        """
        从文章列表处理
        
        Args:
            articles: 文章列表
        
        Returns:
            报告数据
        """
        self.logger.info("开始内容处理流程")
        
        # 处理文章
        report_data = self.content_processor.process_articles(articles)
        
        # 保存报告数据
        storage_config = self.config.get('storage', {})
        output_file = storage_config.get('structured_data_file', 'structured_report.json')
        self.content_processor.save_report_data(report_data, output_file)
        
        return report_data
    
    def process_from_raw_data(self, raw_data_file: str) -> ReportData:
        """
        从原始数据文件处理
        
        Args:
            raw_data_file: 原始数据文件路径
        
        Returns:
            报告数据
        """
        self.logger.info(f"从原始数据文件处理: {raw_data_file}")
        
        # 加载原始数据
        storage_config = self.config.get('storage', {})
        data_dir = storage_config.get('data_dir', 'data')
        raw_data_path = Path(data_dir) / raw_data_file
        
        with open(raw_data_path, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        # 提取所有文章
        articles = []
        for source_result in raw_data.get('sources', []):
            articles.extend([
                Article(**article_data) 
                for article_data in source_result.get('articles', [])
            ])
        
        self.logger.info(f"从原始数据加载了 {len(articles)} 篇文章")
        
        # 处理文章
        return self.process_from_articles(articles)
    
    def process_from_file(self, structured_data_file: str) -> ReportData:
        """
        从结构化数据文件加载
        
        Args:
            structured_data_file: 结构化数据文件路径
        
        Returns:
            报告数据
        """
        return self.content_processor.load_report_data(structured_data_file)
