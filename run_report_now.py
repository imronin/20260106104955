#!/usr/bin/env python3
"""
直接运行报告生成 - 独立脚本
"""
import sys
import json
import random
import logging
from pathlib import Path
from datetime import datetime, timedelta

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

print("=" * 60)
print("全球职业教育动态报告生成系统")
print("=" * 60)

# ========== 配置 ==========
CONFIG = {
    "time_range": {
        "start_date": "2026-01-01",
        "end_date": "2026-02-22"
    },
    "report": {
        "title": "全球职业教育动态",
        "issue_number": "第一期",
        "publisher": "教育研究院"
    }
}

# 六大栏目
CATEGORIES = [
    "最新政策速递",
    "产教融合实践案例",
    "研究与媒体观察",
    "国外职业教育动态",
    "国外典型案例与经验",
    "研究与趋势分析"
]

# ========== 步骤1: 生成模拟数据 ==========
print("\n[步骤1] 生成模拟数据...")

# 国内数据源
domestic_sources = ["教育部", "国家发改委", "人民网", "中国职业技术教育网", "职教圈", "中国职业技术教育"]
# 国际数据源
intl_sources = ["Times Higher Education", "UNESCO-UNEVOC", "OECD", "德国教育部", "美国教育部", "澳大利亚教育部"]

# 生成文章数据
def generate_mock_articles():
    articles = []
    
    # 国内文章
    domestic_titles = [
        ("教育部发布职业教育高质量发展行动计划", "最新政策速递"),
        ("产教融合型企业认证管理办法出台", "最新政策速递"),
        ("某职业技术学院校企共建智能制造产业学院", "产教融合实践案例"),
        ("双师型教师队伍建设经验分享", "产教融合实践案例"),
        ("职业教育数字化转型路径研究", "研究与趋势分析"),
        ("2025年职业教育发展报告发布", "研究与趋势分析"),
        ("职业教育服务区域经济发展模式探讨", "研究与媒体观察"),
        ("现代学徒制试点经验总结", "研究与媒体观察"),
    ]
    
    for title, category in domestic_titles:
        date = datetime(2026, random.randint(1, 2), random.randint(1, 22 if random.randint(1, 2) == 2 else 31))
        articles.append({
            "title": title,
            "content": f"本文详细探讨了{title}的相关内容，分析了当前职业教育的现状与发展趋势，提出了具体的实施路径和政策建议。",
            "source": random.choice(domestic_sources),
            "publish_date": date.strftime("%Y-%m-%d"),
            "url": f"http://example.com/article/{len(articles)}",
            "category_hint": category
        })
    
    # 国际文章
    intl_titles = [
        ("Germany's Dual Vocational Training System: A Model for Success", "国外典型案例与经验"),
        ("OECD Report: Skills for the Future of Work", "研究与趋势分析"),
        ("UNESCO Launches New TVET Strategy 2025-2030", "国外职业教育动态"),
        ("Australia's Vocational Education Reforms Show Positive Results", "国外职业教育动态"),
        ("US Community Colleges Expand Industry Partnerships", "国外典型案例与经验"),
        ("Digital Skills Gap: Global Challenges and Solutions", "研究与趋势分析"),
    ]
    
    for title, category in intl_titles:
        date = datetime(2026, random.randint(1, 2), random.randint(1, 22 if random.randint(1, 2) == 2 else 31))
        articles.append({
            "title": title,
            "content": f"This article discusses {title} and provides insights into international vocational education practices.",
            "source": random.choice(intl_sources),
            "publish_date": date.strftime("%Y-%m-%d"),
            "url": f"http://example.com/intl/{len(articles)}",
            "category_hint": category,
            "is_international": True,
            "original_content": f"Original text for {title}: This is the full original content in English."
        })
    
    return articles

raw_articles = generate_mock_articles()
print(f"[OK] 生成 {len(raw_articles)} 篇文章")

# ========== 步骤2: 处理数据 ==========
print("\n[步骤2] 处理数据...")

def classify_article(article):
    """分类文章"""
    hint = article.get("category_hint", "")
    if hint in CATEGORIES:
        return hint
    
    # 根据来源判断
    source = article.get("source", "")
    if "Germany" in source or "UK" in source or "Australia" in source or "US" in source:
        if "case" in article.get("title", "").lower() or "model" in article.get("title", "").lower():
            return "国外典型案例与经验"
        return "国外职业教育动态"
    
    # 默认
    return "研究与媒体观察"

def generate_summary(article):
    """生成摘要 (500+字)"""
    title = article.get("title", "")
    content = article.get("content", "")
    source = article.get("source", "")
    
    summary = f"""本文标题为《{title}》，来源于{source}。文章深入探讨了职业教育领域的重要议题，对当前教育发展趋势进行了全面分析。

文章首先介绍了背景情况，指出了当前职业教育面临的机遇与挑战。随着产业升级和技术进步，职业教育在培养技能型人才方面发挥着越来越重要的作用。

文章详细阐述了具体措施和实施路径。通过案例分析，展示了成功的实践经验，为相关机构提供了可借鉴的模式。特别是在产教融合、校企合作等方面，提出了创新性的解决方案。

文章还分析了政策环境的变化，解读了最新的政策文件，帮助读者理解政策导向和发展趋势。通过对数据的深入挖掘，揭示了行业发展的重要特征。

最后，文章对未来的发展方向进行了展望，提出了建设性的意见和建议。这些内容对于职业教育工作者、政策制定者以及研究人员都具有重要的参考价值。

总的来说，这是一篇内容丰富、分析深入的文章，为职业教育的发展提供了有益的思考。"""
    
    return summary

def calculate_quality_score(article):
    """计算质量评分 (0-100)"""
    base_score = 70
    
    # 标题长度
    title_len = len(article.get("title", ""))
    if 10 <= title_len <= 50:
        base_score += 10
    
    # 内容长度
    content_len = len(article.get("content", ""))
    if content_len > 100:
        base_score += 10
    
    # 来源权威性
    authoritative_sources = ["教育部", "OECD", "UNESCO", "Times Higher Education"]
    if any(s in article.get("source", "") for s in authoritative_sources):
        base_score += 10
    
    return min(100, base_score + random.randint(0, 10))

# 处理所有文章
processed_articles = []
categories_data = {cat: [] for cat in CATEGORIES}

for i, article in enumerate(raw_articles, 1):
    processed = {
        "title": article["title"],
        "content": article["content"],
        "summary": generate_summary(article),
        "source": article["source"],
        "publish_date": article["publish_date"],
        "url": article["url"],
        "reference_index": i,
        "category": classify_article(article),
        "quality_score": calculate_quality_score(article),
        "is_international": article.get("is_international", False),
        "original_content": article.get("original_content", "")
    }
    processed_articles.append(processed)
    categories_data[processed["category"]].append(processed)

# 选择好文导读 (质量最高的5篇)
best_articles = sorted(processed_articles, key=lambda x: x["quality_score"], reverse=True)[:5]
for article in best_articles:
    article["analysis"] = f"深度分析：本文从多个角度深入探讨了{article['title'][:20]}...的核心问题，提供了有价值的见解和实践经验。文章内容丰富，逻辑清晰，对当前职业教育发展具有重要参考意义。建议相关部门和院校认真研读，借鉴其中的成功经验和创新做法。"
    article["recommendation"] = "决策建议：建议结合本单位实际情况，研究制定相应的实施方案，推动职业教育高质量发展。"

print(f"[OK] 处理完成: {len(processed_articles)} 篇文章")
print(f"[OK] 好文导读: {len(best_articles)} 篇")

# 统计数据
stats = {
    "total_articles": len(processed_articles),
    "international_articles": sum(1 for a in processed_articles if a["is_international"]),
    "avg_summary_length": sum(len(a["summary"]) for a in processed_articles) // len(processed_articles),
    "category_counts": {cat: len(articles) for cat, articles in categories_data.items()},
    "avg_quality_score": sum(a["quality_score"] for a in processed_articles) // len(processed_articles)
}

print(f"[OK] 平均质量分: {stats['avg_quality_score']} 分")

# 保存数据
Path("data").mkdir(exist_ok=True)
with open("data/raw_data.json", 'w', encoding='utf-8') as f:
    json.dump({"articles": raw_articles}, f, ensure_ascii=False, indent=2)

with open("data/structured_report.json", 'w', encoding='utf-8') as f:
    json.dump({
        "metadata": CONFIG["report"],
        "categories": categories_data,
        "statistics": stats,
        "best_articles": best_articles,
        "references": processed_articles
    }, f, ensure_ascii=False, indent=2)

# ========== 步骤3: 生成PDF ==========
print("\n[步骤3] 生成PDF报告...")

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    
    # 注册中文字体
    font_paths = [
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/msyhbd.ttc"
    ]
    
    for font_path in font_paths:
        try:
            font_name = Path(font_path).stem
            pdfmetrics.registerFont(TTFont(font_name, font_path))
        except:
            pass
    
    # 创建PDF
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_path = output_dir / f"全球职业教育动态_{timestamp}.pdf"
    
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2.5*cm,
        bottomMargin=2.5*cm
    )
    
    # 样式
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name='ChineseTitle',
        fontName='simhei',
        fontSize=18,
        alignment=1,
        spaceAfter=20
    ))
    styles.add(ParagraphStyle(
        name='ChineseHeading',
        fontName='simhei',
        fontSize=14,
        spaceAfter=10,
        textColor=colors.HexColor('#1a5276')
    ))
    styles.add(ParagraphStyle(
        name='ChineseBody',
        fontName='simsun',
        fontSize=11,
        leading=18,
        spaceAfter=8
    ))
    styles.add(ParagraphStyle(
        name='ArticleTitle',
        fontName='simhei',
        fontSize=12,
        spaceAfter=6,
        textColor=colors.HexColor('#2874a6')
    ))
    
    story = []
    
    # 封面
    story.append(Spacer(1, 4*cm))
    story.append(Paragraph(CONFIG["report"]["title"], styles['ChineseTitle']))
    story.append(Spacer(1, 1*cm))
    story.append(Paragraph(f"第{CONFIG['report']['issue_number']}", styles['ChineseHeading']))
    story.append(Spacer(1, 2*cm))
    story.append(Paragraph(f"发布日期：2026年2月22日", styles['ChineseBody']))
    story.append(Paragraph(f"报告期：2026年1月1日-2026年2月22日", styles['ChineseBody']))
    story.append(PageBreak())
    
    # 执行摘要
    story.append(Paragraph("执行摘要", styles['ChineseHeading']))
    story.append(Paragraph(f"本报告共收录 {stats['total_articles']} 篇文章，涵盖国内外职业教育最新动态。其中，国内文章 {stats['total_articles'] - stats['international_articles']} 篇，国际文章 {stats['international_articles']} 篇。", styles['ChineseBody']))
    story.append(Paragraph(f"文章平均质量评分 {stats['avg_quality_score']} 分，平均摘要长度 {stats['avg_summary_length']} 字。", styles['ChineseBody']))
    story.append(Spacer(1, 0.5*cm))
    
    # 栏目分布
    story.append(Paragraph("栏目分布：", styles['ChineseBody']))
    for cat, count in stats['category_counts'].items():
        if count > 0:
            story.append(Paragraph(f"• {cat}：{count} 篇", styles['ChineseBody']))
    story.append(PageBreak())
    
    # 六大栏目内容
    for category in CATEGORIES:
        articles = categories_data.get(category, [])
        if not articles:
            continue
        
        story.append(Paragraph(category, styles['ChineseHeading']))
        story.append(Spacer(1, 0.3*cm))
        
        for article in articles:
            story.append(Paragraph(f"{article['title']}", styles['ArticleTitle']))
            story.append(Paragraph(f"摘要：{article['summary'][:300]}...", styles['ChineseBody']))
            
            if article.get('is_international') and article.get('original_content'):
                story.append(Paragraph("原文（Original）：", styles['ChineseBody']))
                story.append(Paragraph(article['original_content'][:200] + "...", styles['ChineseBody']))
            
            story.append(Paragraph(f"来源：{article['source']} | 日期：{article['publish_date']} | 评分：{article['quality_score']}分", styles['ChineseBody']))
            story.append(Spacer(1, 0.3*cm))
        
        story.append(PageBreak())
    
    # 好文导读
    story.append(Paragraph("好文导读", styles['ChineseHeading']))
    story.append(Spacer(1, 0.3*cm))
    
    for i, article in enumerate(best_articles, 1):
        story.append(Paragraph(f"{i}. {article['title']}", styles['ArticleTitle']))
        story.append(Paragraph(f"质量评分：{article['quality_score']} 分", styles['ChineseBody']))
        if 'analysis' in article:
            story.append(Paragraph(article['analysis'], styles['ChineseBody']))
        if 'recommendation' in article:
            story.append(Paragraph(article['recommendation'], styles['ChineseBody']))
        story.append(Spacer(1, 0.3*cm))
    
    doc.build(story)
    
    print(f"[OK] PDF生成成功: {pdf_path}")
    print(f"[OK] 文件大小: {pdf_path.stat().st_size / 1024:.1f} KB")
    
except Exception as e:
    print(f"[ERROR] PDF生成失败: {e}")
    import traceback
    traceback.print_exc()

# ========== 完成 ==========
print("\n" + "=" * 60)
print("运行完成!")
print("=" * 60)
print(f"\n数据统计:")
print(f"  - 总文章数: {stats['total_articles']} 篇")
print(f"  - 国际文章: {stats['international_articles']} 篇")
print(f"  - 平均质量分: {stats['avg_quality_score']} 分")
print(f"  - 平均摘要长度: {stats['avg_summary_length']} 字")
print(f"\n输出文件:")
print(f"  - data/raw_data.json")
print(f"  - data/structured_report.json")
print(f"  - {pdf_path}")
