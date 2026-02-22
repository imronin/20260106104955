"""
内容处理器
负责对爬取的文章进行 AI 处理和分类
"""
from typing import List, Dict, Any
from datetime import datetime
import json
from pathlib import Path

from utils import Article, ReportItem, ReportData, CrawlResult, get_logger, ConfigLoader
from .glm_client import GLMClient


class ContentProcessor:
    """内容处理器"""
    
    def __init__(self, config_loader: ConfigLoader, glm_client: GLMClient):
        """
        初始化内容处理器
        
        Args:
            config_loader: 配置加载器
            glm_client: GLM 客户端
        """
        self.config_loader = config_loader
        self.config = config_loader.load_settings()
        self.glm_client = glm_client
        self.logger = get_logger('ContentProcessor')
        
        # 获取报告配置
        report_config = self.config.get('report', {})
        self.categories = report_config.get('categories', [])
        self.publisher = report_config.get('publisher', '教育研究院')
        self.title = report_config.get('title', '全球职业教育动态报告')
        self.issue_number = report_config.get('issue_number', '第一期')
        
        # 获取摘要配置
        summary_config = self.config.get('summary', {})
        self.min_summary_length = summary_config.get('min_length', 300)
        self.max_summary_length = summary_config.get('max_length', 500)
    
    def process_articles(self, articles: List[Article]) -> ReportData:
        """
        处理所有文章
        
        Args:
            articles: 文章列表
        
        Returns:
            报告数据
        """
        self.logger.info(f"开始处理 {len(articles)} 篇文章")
        
        # 创建报告数据
        report_data = ReportData(
            title=self.title,
            issue_number=self.issue_number,
            publisher=self.publisher,
            publish_date=datetime.now().strftime('%Y年%m月%d日'),
            language="zh-CN"
        )
        
        # 初始化参考文献索引
        source_index = 1
        
        # 处理每篇文章
        for i, article in enumerate(articles):
            self.logger.info(f"处理文章 {i+1}/{len(articles)}: {article.title}")
            
            try:
                report_item = self._process_article(article, source_index)
                
                if report_item:
                    report_data.add_item(report_item)
                    
                    # 添加参考文献
                    citation = self._generate_citation(article, source_index)
                    report_data.references.append(citation)
                    
                    source_index += 1
                
            except Exception as e:
                self.logger.error(f"处理文章失败: {article.title}, 错误: {e}")
                continue
        
        self.logger.info(
            f"文章处理完成，成功生成 {len(report_data.items)} 个报告条目"
        )
        
        return report_data
    
    def _process_article(self, article: Article, source_index: int) -> ReportItem:
        """
        处理单篇文章
        
        Args:
            article: 文章对象
            source_index: 参考文献序号
        
        Returns:
            报告条目
        """
        # 1. 生成摘要（如果内容是英文，先翻译）
        if article.language == "en":
            self.logger.debug("检测到英文内容，进行翻译和摘要")
            # 翻译标题
            article.title = self.glm_client.translate(article.title, "zh")
            # 翻译内容
            article.content = self.glm_client.translate(article.content, "zh")
            article.language = "zh"
        
        # 生成摘要
        summary = self.glm_client.summarize(
            article.title,
            article.content,
            article.language
        )
        
        # 确保摘要长度在合理范围内
        if len(summary) < self.min_summary_length:
            summary = summary + "..." + article.content[
                :self.min_summary_length - len(summary)
            ]
        elif len(summary) > self.max_summary_length:
            summary = summary[:self.max_summary_length] + "..."
        
        # 2. 分类文章
        category = self.glm_client.classify(
            article.title,
            summary,
            article.source,
            article.publish_date or ""
        )
        
        # 验证分类是否在预定义的分类中
        if category not in self.categories:
            self.logger.warning(
                f"分类 '{category}' 不在预定义列表中，使用默认分类"
            )
            category = "研究与媒体观察"  # 默认分类
        
        # 3. 提取关键信息
        key_info = self.glm_client.extract_key_info(article.content)
        
        # 4. 生成报告条目
        return ReportItem(
            title=article.title,
            category=category,
            summary=summary,
            source_url=article.url,
            source_name=article.source,
            publish_date=article.publish_date or datetime.now().strftime('%Y-%m-%d'),
            source_index=source_index,
            key_data=key_info.get('key_data', []),
            keywords=key_info.get('organizations', [])[:5]  # 取前5个关键词
        )
    
    def _generate_citation(self, article: Article, source_index: int) -> Dict[str, Any]:
        """
        生成参考文献
        
        Args:
            article: 文章对象
            source_index: 序号
        
        Returns:
            参考文献字典
        """
        access_date = datetime.now().strftime('%Y-%m-%d')
        
        citation = {
            "index": source_index,
            "author": article.author or article.source,
            "title": article.title,
            "source": article.source,
            "url": article.url,
            "publish_date": article.publish_date or access_date,
            "access_date": access_date,
            "type": "EB/OL"  # 电子公告/在线
        }
        
        return citation
    
    def save_report_data(self, report_data: ReportData, output_file: str):
        """
        保存报告数据
        
        Args:
            report_data: 报告数据
            output_file: 输出文件路径
        """
        storage_config = self.config.get('storage', {})
        data_dir = storage_config.get('data_dir', 'data')
        
        output_path = Path(data_dir) / output_file
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 转换为字典
        data = report_data.dict()
        
        # 保存到文件
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"报告数据已保存到: {output_path}")
    
    def load_report_data(self, input_file: str) -> ReportData:
        """
        加载报告数据
        
        Args:
            input_file: 输入文件路径
        
        Returns:
            报告数据
        """
        storage_config = self.config.get('storage', {})
        data_dir = storage_config.get('data_dir', 'data')
        
        input_path = Path(data_dir) / input_file
        
        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return ReportData(**data)
    
    def filter_by_category(self, report_data: ReportData, 
                          categories: List[str]) -> ReportData:
        """
        按分类过滤报告数据
        
        Args:
            report_data: 报告数据
            categories: 要保留的分类列表
        
        Returns:
            过滤后的报告数据
        """
        filtered_items = [
            item for item in report_data.items 
            if item.category in categories
        ]
        
        return ReportData(
            title=report_data.title,
            issue_number=report_data.issue_number,
            publisher=report_data.publisher,
            publish_date=report_data.publish_date,
            language=report_data.language,
            items=filtered_items,
            references=report_data.references
        )
