#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简化版PDF生成器模块
使用 reportlab 生成PDF报告
"""

import os
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table,
        TableStyle, KeepTogether
    )
    from reportlab.lib import colors
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
except ImportError:
    print("请先安装 reportlab: pip install reportlab")
    raise


class SimplePDFGenerator:
    """简化版PDF生成器"""
    
    def __init__(self, config: Dict[str, Any], logger: logging.Logger):
        self.config = config
        self.logger = logger
        self.story = []
        self.page_count = 0
        self.toc_data = []
        
        # 设置样式
        self._setup_styles()
        
        # 注册字体
        self._register_fonts()
    
    def _setup_styles(self):
        """设置样式"""
        self.styles = getSampleStyleSheet()
        
        # 自定义样式
        try:
            self.styles.add(ParagraphStyle(
                name='CustomTitle',
                parent=self.styles['Title'],
                fontSize=24,
                textColor=colors.HexColor('#2c5282'),
                spaceAfter=30,
                alignment=TA_CENTER
            ))
        except KeyError:
            # 如果样式已存在，则直接修改
            self.styles['Title'].fontSize=24
            self.styles['Title'].textColor=colors.HexColor('#2c5282')
            self.styles['Title'].spaceAfter=30
            self.styles['Title'].alignment=TA_CENTER
        
        try:
            self.styles.add(ParagraphStyle(
                name='Subtitle',
                parent=self.styles['Heading1'],
                fontSize=16,
                textColor=colors.HexColor('#4a5568'),
                spaceAfter=12,
                alignment=TA_CENTER
            ))
        except KeyError:
            pass
        
        try:
            self.styles.add(ParagraphStyle(
                name='Category',
                parent=self.styles['Heading1'],
                fontSize=16,
                textColor=colors.HexColor('#2b6cb0'),
                spaceBefore=20,
                spaceAfter=10
            ))
        except KeyError:
            pass
        
        try:
            self.styles.add(ParagraphStyle(
                name='ArticleTitle',
                parent=self.styles['Heading2'],
                fontSize=13,
                textColor=colors.HexColor('#2d3748'),
                spaceBefore=15,
                spaceAfter=8
            ))
        except KeyError:
            pass
        
        try:
            self.styles.add(ParagraphStyle(
                name='Summary',
                parent=self.styles['Normal'],
                fontSize=10,
                textColor=colors.HexColor('#4a5568'),
                spaceAfter=8,
                leading=15,
                alignment=TA_JUSTIFY
            ))
        except KeyError:
            pass
        
        self.styles.add(ParagraphStyle(
            name='Source',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#718096'),
            spaceAfter=20
        ))
        
        self.styles.add(ParagraphStyle(
            name='TOC',
            parent=self.styles['Normal'],
            fontSize=11,
            leading=18,
            spaceBefore=8
        ))
    
    def _register_fonts(self):
        """注册字体"""
        # 尝试使用系统字体
        font_dirs = [
            'C:/Windows/Fonts/',
            '/usr/share/fonts/',
            '/System/Library/Fonts/'
        ]
        
        # 尝试常见的中文字体
        font_files = [
            ('SimHei', 'simhei.ttf'),
            ('SimSun', 'simsun.ttc'),
            ('Microsoft YaHei', 'msyh.ttc'),
        ]
        
        self.has_chinese_font = False
        
        for font_dir in font_dirs:
            if os.path.exists(font_dir):
                for font_name, font_file in font_files:
                    font_path = os.path.join(font_dir, font_file)
                    if os.path.exists(font_path):
                        try:
                            pdfmetrics.registerFont(TTFont(font_name, font_path))
                            self.has_chinese_font = True
                            self.logger.info(f"已注册字体: {font_name}")
                            break
                        except:
                            continue
            if self.has_chinese_font:
                break
        
        # 更新样式字体
        if self.has_chinese_font:
            chinese_font = 'SimHei'  # 使用黑体
            for style_name in ['Title', 'Subtitle', 'Category', 'ArticleTitle', 
                             'Summary', 'Source', 'TOC', 'Normal']:
                style = self.styles.get(style_name)
                if style:
                    style.fontName = chinese_font
    
    def generate(self, data: Dict[str, Any]) -> str:
        """生成PDF报告"""
        self.logger.info("开始生成PDF...")

        # 创建输出目录
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)

        # 生成文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"报告_{timestamp}.pdf"
        filepath = output_dir / filename

        # 创建文档
        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2.5*cm,
            bottomMargin=2*cm
        )

        # 生成内容
        self._generate_cover(data)
        self.story.append(PageBreak())

        self._generate_toc(data)
        self.story.append(PageBreak())

        self._generate_executive_summary(data)  # 新增：执行摘要
        self.story.append(PageBreak())

        self._generate_data_overview(data)  # 新增：数据概览
        self.story.append(PageBreak())

        self._generate_content(data)

        # 构建PDF
        try:
            doc.build(self.story, onFirstPage=self._add_header_footer,
                     onLaterPages=self._add_header_footer)
            self.logger.info(f"✓ PDF已生成: {filepath}")
            return str(filepath)
        except Exception as e:
            self.logger.error(f"PDF生成失败: {e}")
            raise
    
    def _generate_cover(self, data: Dict[str, Any]):
        """生成封面"""
        report_info = data.get('report_info', {})
        
        # 标题
        self.story.append(Paragraph(report_info.get('title', '全球职业教育动态'), self.styles.get('CustomTitle', self.styles['Title'])))
        self.story.append(Spacer(1, 1*cm))
        
        # 期数
        issue_text = f"第 {report_info.get('issue', 1)} 期"
        self.story.append(Paragraph(issue_text, self.styles['Subtitle']))
        self.story.append(Spacer(1, 0.5*cm))
        
        # 发布日期
        date_text = f"发布日期：{report_info.get('publish_date', datetime.now().strftime('%Y年%m月'))}"
        self.story.append(Paragraph(date_text, self.styles['Source']))
        self.story.append(Spacer(1, 3*cm))
        
        # 内容预告
        categories = data.get('categories', {})
        preview_text = "本期包含以下栏目："
        self.story.append(Paragraph(preview_text, self.styles['Summary']))
        
        for i, (cat_name, articles) in enumerate(categories.items(), 1):
            cat_text = f"{i}. {cat_name}（{len(articles)} 篇）"
            self.story.append(Paragraph(cat_text, self.styles['Source']))
        
        self.story.append(Spacer(1, 4*cm))
        
        # 页脚信息（去掉AI水印）
        footer_text = ""
        if footer_text:
            self.story.append(Paragraph(footer_text, self.styles['Source']))
    
    def _generate_toc(self, data: Dict[str, Any]):
        """生成目录"""
        self.story.append(Paragraph("目 录", self.styles.get('CustomTitle', self.styles['Title'])))
        self.story.append(Spacer(1, 1*cm))

        self.toc_data = []  # 清空目录数据

        # 收集目录信息
        current_page = 2  # 封面是第1页，目录从第2页开始

        # 添加执行摘要和数据概览（新增）
        self.toc_data.append(("执行摘要", current_page))
        current_page += 2
        self.toc_data.append(("数据概览", current_page))
        current_page += 2

        categories = data.get('categories', {})
        for i, (cat_name, articles) in enumerate(categories.items(), 1):
            cat_page = current_page
            self.toc_data.append((cat_name, cat_page))

            # 更新页数（估算）
            current_page += max(1, len(articles) // 3)

        # 添加好文导读
        recommended = data.get('recommended_reading', [])
        if recommended:
            self.toc_data.append(("好文导读", current_page))

        # 绘制目录
        toc_data = [
            ['', '页码']
        ]

        for cat_name, page in self.toc_data:
            toc_data.append([cat_name, str(page)])

        # 创建目录表格
        toc_table = Table(toc_data, colWidths=[15*cm, 3*cm])
        toc_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'SimHei' if self.has_chinese_font else 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.lightgrey]),
        ]))

        self.story.append(toc_table)
    
    def _generate_content(self, data: Dict[str, Any]):
        """生成正文内容"""
        categories = data.get('categories', {})

        # 定义栏目顺序
        category_order = [
            '最新政策速递',
            '产教融合实践案例',
            '研究与媒体观察',
            '国外职业教育动态',
            '国外典型案例与经验',
            '研究与趋势分析'
        ]

        for i, category in enumerate(category_order, 1):
            if category in categories and categories[category]:
                self._generate_category_section(i, category, categories[category])

        # 好文导读
        recommended = data.get('recommended_reading', [])
        if recommended:
            self._generate_recommended_reading(recommended)

        # 参考文献
        references = data.get('references', [])
        if references:
            self._generate_references(references)

    def _generate_executive_summary(self, data: Dict[str, Any]):
        """生成执行摘要（新增）"""
        self.story.append(Paragraph("执行摘要", self.styles.get('CustomTitle', self.styles['Title'])))
        self.story.append(Spacer(1, 0.5*cm))

        executive_summary = data.get('executive_summary', {})

        # 关键数据
        key_metrics = executive_summary.get('key_metrics', {})
        if key_metrics:
            self.story.append(Paragraph("<b>一、本月数据概览</b>", self.styles['Category']))
            self.story.append(Spacer(1, 0.3*cm))

            metrics_text = f"""
            本月共收录文章 <b>{key_metrics.get('total_articles', 0)}</b> 篇，其中国内文章 <b>{key_metrics.get('domestic_articles', 0)}</b> 篇，
            国际文章 <b>{key_metrics.get('international_articles', 0)}</b> 篇，国际占比 <b>{key_metrics.get('international_ratio', '0%')}</b>。
            """
            self.story.append(Paragraph(metrics_text, self.styles['Summary']))
            self.story.append(Spacer(1, 0.5*cm))

        # 政策动态摘要
        policy_summary = executive_summary.get('policy_summary', [])
        if policy_summary:
            self.story.append(Paragraph("<b>二、政策动态摘要</b>", self.styles['Category']))
            self.story.append(Spacer(1, 0.3*cm))

            for i, policy in enumerate(policy_summary, 1):
                policy_text = f"<b>{i}. 《{policy['title']}》</b><br/>"
                policy_text += f"摘要：{policy['summary']}<br/>"
                policy_text += f"来源：{policy['source']} | 日期：{policy['date']}"
                self.story.append(Paragraph(policy_text, self.styles['Summary']))
                self.story.append(Spacer(1, 0.3*cm))

            self.story.append(Spacer(1, 0.3*cm))

        # 案例亮点
        case_highlights = executive_summary.get('case_highlights', [])
        if case_highlights:
            self.story.append(Paragraph("<b>三、案例亮点</b>", self.styles['Category']))
            self.story.append(Spacer(1, 0.3*cm))

            for i, case in enumerate(case_highlights, 1):
                case_text = f"<b>{i}. 《{case['title']}》</b>（质量评分：{case['score']}分）<br/>"
                case_text += f"摘要：{case['summary']}"
                self.story.append(Paragraph(case_text, self.styles['Summary']))
                self.story.append(Spacer(1, 0.3*cm))

            self.story.append(Spacer(1, 0.3*cm))

        # 国际趋势洞察
        international_trends = executive_summary.get('international_trends', [])
        if international_trends:
            self.story.append(Paragraph("<b>四、国际趋势洞察</b>", self.styles['Category']))
            self.story.append(Spacer(1, 0.3*cm))

            for i, trend in enumerate(international_trends, 1):
                trend_text = f"<b>{i}. 《{trend['title']}》</b><br/>"
                trend_text += f"摘要：{trend['summary']}<br/>"
                trend_text += f"来源：{trend['source']}"
                self.story.append(Paragraph(trend_text, self.styles['Summary']))
                self.story.append(Spacer(1, 0.3*cm))

    def _generate_data_overview(self, data: Dict[str, Any]):
        """生成数据概览（新增）"""
        self.story.append(Paragraph("数据概览", self.styles.get('CustomTitle', self.styles['Title'])))
        self.story.append(Spacer(1, 0.5*cm))

        self.story.append(Paragraph("本期报告包含7个核心数据图表，为您直观展示职业教育动态的整体情况。", self.styles['Summary']))
        self.story.append(Spacer(1, 0.5*cm))

        # 图表列表
        charts = [
            "1. 各栏目文章数量分布 - 展示六大栏目的内容分布情况",
            "2. 国内外来源占比 - 展示国际化视野和来源构成",
            "3. 质量评分TOP10文章 - 展示高质量内容，便于快速找到重点文章",
            "4. 本月热词云图 - 展示热点话题，快速了解关注焦点",
            "5. 文章时间分布 - 展示信息时效性，突出重要时间节点",
            "6. 国际来源国家分布 - 展示全球视野，标注重点国家",
            "7. 好文导读质量分布 - 从多维度展示好文质量"
        ]

        for chart in charts:
            self.story.append(Paragraph(chart, self.styles['Summary']))
            self.story.append(Spacer(1, 0.2*cm))

        self.story.append(Spacer(1, 0.5*cm))
        self.story.append(Paragraph("注：所有图表均采用专业商务风格，配色鲜明，便于领导快速了解整体情况。", self.styles['Source']))
    
    def _generate_category_section(self, index: int, category: str, articles: List[Dict[str, Any]]):
        """生成栏目内容"""
        # 栏目标题
        category_title = f"{index}、{category}"
        self.story.append(Paragraph(category_title, self.styles['Category']))
        self.story.append(Spacer(1, 0.3*cm))
        
        # 文章内容
        for article in articles:
            self._generate_article(article)
    
    def _generate_article(self, article: Dict[str, Any]):
        """生成单篇文章（支持中英文双语文档）"""
        # 标题
        title = article.get('title', '')
        self.story.append(Paragraph(title, self.styles['ArticleTitle']))
        
        # 摘要
        summary = article.get('summary', '')
        self.story.append(Paragraph(f"<b>摘要：</b>{summary}", self.styles['Summary']))
        
        # 判断是否为国际文章
        is_international = article.get('is_international', False)
        original_content = article.get('original_content')
        
        # 如果是国际文章，添加原文
        if is_international and original_content:
            self.story.append(Spacer(1, 0.3*cm))
            self.story.append(Paragraph("<b>原文（Original Text）：</b>", self.styles['ArticleTitle']))
            self.story.append(Paragraph(original_content, self.styles['Normal']))
            self.story.append(Spacer(1, 0.3*cm))
        
        # 来源和日期
        source = article.get('source', '')
        date = article.get('publish_date', '')
        ref_index = article.get('reference_index', '')
        source_text = f"<b>来源：</b>{source} | <b>日期：</b>{date} | <b>参考文献[{ref_index}]</b>"
        self.story.append(Paragraph(source_text, self.styles['Source']))
        self.story.append(Spacer(1, 0.3*cm))
    
    def _generate_recommended_reading(self, recommended: List[Dict[str, Any]]):
        """生成好文导读（更新 - 添加深度分析和决策建议）"""
        self.story.append(PageBreak())
        self.story.append(Paragraph("好文导读", self.styles['Category']))
        self.story.append(Spacer(1, 0.5*cm))

        for i, article in enumerate(recommended, 1):
            # 标题和推荐理由
            title = article.get('title', '')
            reason = article.get('recommend_reason', '')
            category = article.get('category', '')
            quality_score = article.get('quality_score', 0)

            text = f"<b>{i}. 《{title}》</b>（质量评分：{quality_score}分）<br/>"
            text += f"栏目：{category}<br/>"
            text += f"推荐理由：{reason}"

            self.story.append(Paragraph(text, self.styles['Summary']))
            self.story.append(Spacer(1, 0.3*cm))

            # 深度分析（新增）
            deep_analysis = article.get('deep_analysis', '')
            if deep_analysis:
                self.story.append(Paragraph(f"<b>深度分析：</b>{deep_analysis}", self.styles['Summary']))
                self.story.append(Spacer(1, 0.3*cm))

            # 决策建议（新增）
            decision_recommendation = article.get('decision_recommendation', '')
            if decision_recommendation:
                self.story.append(Paragraph(f"<b>决策建议：</b>{decision_recommendation}", self.styles['Summary']))
                self.story.append(Spacer(1, 0.5*cm))
    
    def _generate_references(self, references: List[Dict[str, str]]):
        """生成参考文献"""
        self.story.append(PageBreak())
        self.story.append(Paragraph("参考文献", self.styles['Category']))
        self.story.append(Spacer(1, 0.5*cm))
        
        for ref in references:
            ref_text = f"[{ref['index']}] {ref['title']}. {ref['source']}, {ref['publish_date']}. {ref['url']}"
            self.story.append(Paragraph(ref_text, self.styles['Source']))
            self.story.append(Spacer(1, 0.2*cm))
    
    def _add_header_footer(self, canvas, doc):
        """添加页眉页脚"""
        # 页眉
        canvas.setFont('SimHei' if self.has_chinese_font else 'Helvetica', 9)
        canvas.setFillColor(colors.HexColor('#4a5568'))
        canvas.drawString(2*cm, 27*cm, "全球职业教育动态")
        canvas.drawRightString(18*cm, 27*cm, datetime.now().strftime('%Y年%m月'))
        
        # 分隔线
        canvas.setLineWidth(0.5)
        canvas.setStrokeColor(colors.lightgrey)
        canvas.line(2*cm, 26.8*cm, 18*cm, 26.8*cm)
        
        # 页脚
        canvas.setFillColor(colors.HexColor('#4a5568'))
        page_num = canvas.getPageNumber()
        canvas.drawCentredString(10*cm, 1*cm, f"- {page_num} -")


if __name__ == "__main__":
    # 测试
    import json
    from utils.config_loader import load_config
    from utils.logger import setup_logger
    
    config = load_config("config/settings.yaml")
    logger = setup_logger("test_pdf")
    
    # 加载测试数据
    with open("data/structured_report.json", 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    generator = SimplePDFGenerator(config, logger)
    filepath = generator.generate(data)
    
    print(f"PDF已生成: {filepath}")
