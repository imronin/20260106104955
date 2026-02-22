"""
PDF 生成器
使用 WeasyPrint 和 Jinja2 生成 PDF 报告
"""
from typing import List, Dict, Any
from pathlib import Path
from datetime import datetime
import json

from jinja2 import Environment, FileSystemLoader, Template
from weasyprint import HTML, CSS

from utils import ReportData, get_logger, ConfigLoader


class PDFGenerator:
    """PDF 生成器"""
    
    def __init__(self, config_loader: ConfigLoader):
        """
        初始化 PDF 生成器
        
        Args:
            config_loader: 配置加载器
        """
        self.config_loader = config_loader
        self.config = config_loader.load_settings()
        self.logger = get_logger('PDFGenerator')
        
        # 获取 PDF 配置
        pdf_config = self.config.get('pdf', {})
        self.output_dir = Path(pdf_config.get('output_dir', 'output'))
        self.template_dir = Path(pdf_config.get('template_dir', 'generators/templates'))
        self.css_dir = Path(pdf_config.get('css_dir', 'generators/styles'))
        self.font_path = pdf_config.get('font_path', 'fonts')
        
        # 初始化 Jinja2 环境
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            autoescape=True
        )
        
        # 确保输出目录存在
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_pdf(self, report_data: ReportData, output_filename: str = None) -> str:
        """
        生成 PDF 报告
        
        Args:
            report_data: 报告数据
            output_filename: 输出文件名（可选）
        
        Returns:
            生成的 PDF 文件路径
        """
        self.logger.info("开始生成 PDF 报告")
        
        # 生成文件名
        if output_filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_filename = f"报告_{timestamp}.pdf"
        
        output_path = self.output_dir / output_filename
        
        try:
            # 准备模板数据
            template_data = self._prepare_template_data(report_data)
            
            # 渲染 HTML
            html_content = self._render_html(template_data)
            
            # 加载 CSS
            css_content = self._load_css()
            
            # 生成 PDF
            HTML(string=html_content).write_pdf(
                target=str(output_path),
                stylesheets=[CSS(string=css_content)]
            )
            
            self.logger.info(f"PDF 报告已生成: {output_path}")
            return str(output_path)
            
        except Exception as e:
            self.logger.error(f"PDF 生成失败: {e}")
            raise
    
    def _prepare_template_data(self, report_data: ReportData) -> Dict[str, Any]:
        """
        准备模板数据
        
        Args:
            report_data: 报告数据
        
        Returns:
            模板数据字典
        """
        # 获取所有分类
        categories = self._get_categories_with_items(report_data)
        
        # 生成分类编号
        chinese_numbers = ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十']
        for i, category in enumerate(categories):
            category['number'] = chinese_numbers[i] if i < len(chinese_numbers) else str(i + 1)
        
        return {
            'report': {
                'title': report_data.title,
                'issue_number': report_data.issue_number,
                'publisher': report_data.publisher,
                'publish_date': report_data.publish_date,
                'language': report_data.language
            },
            'categories': categories,
            'css_path': str(self.css_dir / 'report.css').replace('\\', '/')
        }
    
    def _get_categories_with_items(self, report_data: ReportData) -> List[Dict[str, Any]]:
        """
        获取分类及其条目
        
        Args:
            report_data: 报告数据
        
        Returns:
            分类列表
        """
        # 获取配置中的分类
        report_config = self.config.get('report', {})
        category_names = report_config.get('categories', [])
        
        categories = []
        
        for category_name in category_names:
            # 获取该分类下的所有条目
            items = [
                item.dict() for item in report_data.items
                if item.category == category_name
            ]
            
            categories.append({
                'name': category_name,
                'items': items,
                'count': len(items)
            })
        
        return categories
    
    def _render_html(self, template_data: Dict[str, Any]) -> str:
        """
        渲染 HTML
        
        Args:
            template_data: 模板数据
        
        Returns:
            HTML 字符串
        """
        # 这里可以合并多个模板（封面、目录、内容）
        # 为了简化，我们使用单一模板
        
        template = self.jinja_env.get_template('content.html')
        return template.render(**template_data)
    
    def _load_css(self) -> str:
        """
        加载 CSS 样式
        
        Returns:
            CSS 字符串
        """
        css_path = self.css_dir / 'report.css'
        
        if css_path.exists():
            with open(css_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            self.logger.warning(f"CSS 文件不存在: {css_path}")
            return ""
    
    def generate_html_preview(self, report_data: ReportData, output_filename: str = None) -> str:
        """
        生成 HTML 预览文件
        
        Args:
            report_data: 报告数据
            output_filename: 输出文件名（可选）
        
        Returns:
            生成的 HTML 文件路径
        """
        self.logger.info("生成 HTML 预览")
        
        if output_filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_filename = f"报告_{timestamp}.html"
        
        output_path = self.output_dir / output_filename
        
        # 准备模板数据
        template_data = self._prepare_template_data(report_data)
        
        # 渲染 HTML
        html_content = self._render_html(template_data)
        
        # 保存 HTML 文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        self.logger.info(f"HTML 预览已生成: {output_path}")
        return str(output_path)
