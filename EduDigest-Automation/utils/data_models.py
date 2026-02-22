"""
数据模型
定义系统中使用的数据结构
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class Article(BaseModel):
    """文章数据模型"""
    title: str = Field(..., description="文章标题")
    content: str = Field(..., description="文章正文内容")
    url: str = Field(..., description="文章原始链接")
    source: str = Field(..., description="来源网站")
    publish_date: Optional[str] = Field(None, description="发布日期")
    crawl_date: str = Field(default_factory=lambda: datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    author: Optional[str] = Field(None, description="作者")
    category: Optional[str] = Field(None, description="分类")
    language: str = Field(default="zh", description="语言：zh/en")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "关于推进现代职业教育体系建设的意见",
                "content": "为贯彻落实党的二十大精神...",
                "url": "https://www.moe.gov.cn/article/123456",
                "source": "教育部",
                "publish_date": "2025-12-15",
                "author": "教育部",
                "category": "最新政策速递",
                "language": "zh"
            }
        }


class ReportItem(BaseModel):
    """报告条目模型"""
    title: str = Field(..., description="标题")
    category: str = Field(..., description="栏目分类")
    summary: str = Field(..., description="摘要内容")
    source_url: str = Field(..., description="原始链接")
    source_name: str = Field(..., description="来源名称")
    publish_date: str = Field(..., description="发布日期")
    source_index: int = Field(..., description="参考文献序号")
    key_data: Optional[List[str]] = Field(default_factory=list, description="关键数据")
    keywords: Optional[List[str]] = Field(default_factory=list, description="关键词")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "关于推进现代职业教育体系建设的意见",
                "category": "最新政策速递",
                "summary": "本文为教育部发布的关于推进现代职业教育体系建设的政策文件...",
                "source_url": "https://www.moe.gov.cn/article/123456",
                "source_name": "教育部",
                "publish_date": "2025-12-15",
                "source_index": 1,
                "key_data": ["投入资金100亿元", "覆盖1000所院校"],
                "keywords": ["职业教育", "体系建设", "政策"]
            }
        }


class ReportData(BaseModel):
    """完整报告数据模型"""
    title: str = Field(..., description="报告标题")
    issue_number: str = Field(..., description="期数")
    publisher: str = Field(..., description="发布单位")
    publish_date: str = Field(default_factory=lambda: datetime.now().strftime('%Y年%m月%d日'))
    language: str = Field(default="zh-CN", description="报告语言")
    items: List[ReportItem] = Field(default_factory=list, description="报告条目列表")
    references: List[dict] = Field(default_factory=list, description="参考文献列表")
    
    def add_item(self, item: ReportItem):
        """添加报告条目"""
        self.items.append(item)
    
    def get_items_by_category(self, category: str) -> List[ReportItem]:
        """根据分类获取条目"""
        return [item for item in self.items if item.category == category]
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "全球职业教育动态报告",
                "issue_number": "第一期",
                "publisher": "教育研究院",
                "publish_date": "2026年01月06日",
                "language": "zh-CN",
                "items": [],
                "references": []
            }
        }


class CrawlResult(BaseModel):
    """爬取结果模型"""
    success: bool = Field(..., description="是否成功")
    source: str = Field(..., description="数据源名称")
    url: str = Field(..., description="爬取的 URL")
    articles: List[Article] = Field(default_factory=list, description="爬取到的文章列表")
    error_message: Optional[str] = Field(None, description="错误信息")
    crawl_time: str = Field(default_factory=lambda: datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "source": "教育部",
                "url": "https://www.moe.gov.cn",
                "articles": [],
                "error_message": None,
                "crawl_time": "2026-01-06 10:30:00"
            }
        }
