#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
EduDigest-Automation 演示脚本
展示项目结构和功能，无需安装依赖
"""

import os
import json
from pathlib import Path
from datetime import datetime


def print_banner():
    """打印欢迎横幅"""
    print("=" * 70)
    print(" " * 15 + "EduDigest-Automation 演示")
    print(" " * 12 + "职业教育动态自动报告生成系统")
    print("=" * 70)
    print()


def show_project_structure():
    """展示项目结构"""
    print("\n📁 项目结构:")
    print("-" * 70)
    
    structure = """
EduDigest-Automation/
├── config/                    # 配置文件目录
│   ├── settings.yaml         # 主配置文件
│   ├── prompts.yaml          # AI提示词配置
│   └── .env.example          # 环境变量示例
├── crawlers/                  # 爬虫模块
│   ├── base_crawler.py       # 基础爬虫类
│   ├── scrapy_crawler.py     # Scrapy爬虫
│   ├── playwright_crawler.py # Playwright动态爬虫
│   └── crawler_manager.py   # 爬虫管理器
├── processors/               # 数据处理模块
│   ├── glm_client.py         # GLM-4.7客户端
│   ├── content_processor.py  # 内容处理器
│   └── processor_manager.py  # 处理器管理器
├── generators/                # PDF生成模块
│   ├── templates/            # HTML模板
│   │   ├── cover.html        # 封面模板
│   │   ├── toc.html          # 目录模板
│   │   └── content.html      # 内容模板
│   ├── styles/               # CSS样式
│   │   └── report.css        # 报告样式
│   ├── pdf_generator.py      # PDF生成器
│   └── generator_manager.py  # 生成器管理器
├── utils/                     # 工具模块
│   ├── config_loader.py      # 配置加载
│   ├── logger.py             # 日志系统
│   └── data_models.py        # 数据模型
├── data/                      # 数据目录（运行时生成）
│   ├── raw_data.json         # 原始数据
│   └── structured_report.json # 结构化数据
├── output/                    # 输出目录（运行时生成）
│   └── 报告_YYYYMMDD_HHMMSS.pdf
├── logs/                      # 日志目录
│   └── app.log
├── main.py                   # 完整版主程序
├── simple_main.py            # 简化版主程序
├── simple_crawler.py         # 简化版爬虫
├── simple_processor.py       # 简化版处理器
├── simple_pdf_generator.py   # 简化版PDF生成器
├── quickstart.py             # 快速启动脚本
└── requirements.txt          # 依赖包列表
    """
    print(structure)


def show_data_flow():
    """展示数据流程"""
    print("\n🔄 数据流程:")
    print("-" * 70)
    
    flow = """
1. 配置阶段
   └─> 读取 config/settings.yaml
   └─> 加载关键词、数据源、时间范围

2. 数据抓取
   └─> Scrapy 爬取静态网页
   └─> Playwright 爬取动态网页
   └─> 多源数据采集（教育部、发改委、THE、UNESCO等）
   └─> 输出: raw_data.json

3. 智能处理
   └─> GLM-4.7 API 调用
   └─> 自动分类（六大栏目）
   └─> 生成摘要（300-500字）
   └─> 中英文翻译
   └─> 文献引用管理
   └─> 输出: structured_report.json

4. PDF生成
   └─> Jinja2 渲染HTML模板
   └─> WeasyPrint 转换为PDF
   └─> 自动封面、目录、页码
   └─> 专业排版样式
   └─> 输出: 报告_YYYYMMDD_HHMMSS.pdf
    """
    print(flow)


def show_categories():
    """展示分类体系"""
    print("\n📊 六大栏目分类:")
    print("-" * 70)
    
    categories = [
        {
            'name': '最新政策速递',
            'description': '国内职业教育相关政策文件、通知、方案等',
            'sources': ['教育部', '国家发改委', '人社部']
        },
        {
            'name': '产教融合实践案例',
            'description': '校企合作、产业学院、实训基地等成功案例',
            'sources': ['职业院校官网', '教育媒体报道']
        },
        {
            'name': '研究与媒体观察',
            'description': '学术研究、深度报道、评论分析',
            'sources': ['人民论坛', '教育媒体', '学术期刊']
        },
        {
            'name': '国外职业教育动态',
            'description': '国际职业教育政策、趋势、新闻',
            'sources': ['THE', 'UNESCO', 'OECD', 'Cedefop']
        },
        {
            'name': '国外典型案例与经验',
            'description': '德国双元制、日本模式等国外办学模式',
            'sources': ['国际教育组织', '国外高校官网']
        },
        {
            'name': '研究与趋势分析',
            'description': '宏观报告、数据预测、行业趋势',
            'sources': ['咨询机构', '研究部门', '数据报告']
        }
    ]
    
    for i, cat in enumerate(categories, 1):
        print(f"\n{i}. {cat['name']}")
        print(f"   描述: {cat['description']}")
        print(f"   数据源: {', '.join(cat['sources'])}")


def show_sample_data():
    """展示示例数据"""
    print("\n📝 示例数据结构:")
    print("-" * 70)
    
    sample_raw = {
        "crawl_time": "2025-01-06T10:30:00",
        "time_range": {
            "start": "2025-12-01",
            "end": "2026-01-06"
        },
        "articles": [
            {
                "title": "教育部办公厅关于深化产教融合试点工作的通知",
                "content": "为贯彻落实《国家职业教育改革实施方案》...",
                "publish_date": "2025-12-15",
                "source": "教育部",
                "url": "https://www.moe.gov.cn/...",
                "category_hint": "policy"
            }
        ]
    }
    
    print("\n原始数据 (raw_data.json):")
    print(json.dumps(sample_raw, ensure_ascii=False, indent=2)[:500] + "...")
    
    sample_structured = {
        "report_info": {
            "title": "全球职业教育动态",
            "issue": 1,
            "publish_date": "2026年1月"
        },
        "categories": {
            "最新政策速递": [
                {
                    "title": "教育部办公厅关于深化产教融合试点工作的通知",
                    "summary": "为贯彻落实《国家职业教育改革实施方案》...",
                    "content": "为贯彻落实《国家职业教育改革实施方案》...",
                    "publish_date": "2025-12-15",
                    "source": "教育部",
                    "reference_index": 1
                }
            ]
        },
        "references": [
            {
                "index": 1,
                "title": "教育部办公厅关于深化产教融合试点工作的通知",
                "source": "教育部",
                "url": "https://www.moe.gov.cn/...",
                "publish_date": "2025-12-15"
            }
        ]
    }
    
    print("\n结构化数据 (structured_report.json):")
    print(json.dumps(sample_structured, ensure_ascii=False, indent=2)[:600] + "...")


def show_comparison():
    """展示完整版 vs 简化版对比"""
    print("\n⚖️ 完整版 vs 简化版对比:")
    print("-" * 70)
    
    comparison = """
功能模块            完整版                    简化版
─────────────────────────────────────────────────────────────
爬虫技术           Playwright + Scrapy      requests + 模拟数据
AI处理             GLM-4.7 API              规则引擎
网页抓取           真实网站                  模拟数据
翻译功能           自动翻译                  保留原文
PDF生成            WeasyPrint                ReportLab
排版样式           HTML+CSS                  ReportLab样式
依赖包             ~20个                     4个
安装难度           中等                      简单
适用场景           生产环境                  演示、测试
─────────────────────────────────────────────────────────────

推荐使用:
• 学习/测试: 简化版 (simple_main.py)
• 正式使用: 完整版 (main.py) - 需要配置 API Key
    """
    print(comparison)


def show_next_steps():
    """展示后续步骤"""
    print("\n✅ 后续操作步骤:")
    print("-" * 70)
    
    steps = """
1. 安装完整版 Python
   访问: https://www.python.org/downloads/
   安装时勾选 "Add Python to PATH"

2. 重新打开命令提示符（重要！）

3. 安装依赖包
   cd c:/Users/Administrator/CodeBuddy/20260106104955/EduDigest-Automation
   pip install -r requirements_simple.txt

4. 运行项目
   python simple_main.py

5. 查看输出
   - data/raw_data.json          原始数据
   - data/structured_report.json  处理后数据
   - output/报告_*.pdf            PDF报告
   - logs/simple_app.log          运行日志

6. 升级到完整版（可选）
   pip install -r requirements.txt
   playwright install chromium
   # 配置 .env 文件中的 GLM_API_KEY
   python main.py
    """
    print(steps)


def show_project_stats():
    """展示项目统计"""
    print("\n📊 项目统计:")
    print("-" * 70)
    
    project_root = Path(__file__).parent
    
    # 统计文件数量
    total_files = 0
    python_files = 0
    yaml_files = 0
    html_files = 0
    css_files = 0
    
    for root, dirs, files in os.walk(project_root):
        # 跳过 __pycache__ 等目录
        dirs[:] = [d for d in dirs if d not in ['__pycache__', '.git']]
        
        for file in files:
            if file.endswith('.py'):
                python_files += 1
            elif file.endswith('.yaml') or file.endswith('.yml'):
                yaml_files += 1
            elif file.endswith('.html'):
                html_files += 1
            elif file.endswith('.css'):
                css_files += 1
            total_files += 1
    
    print(f"总文件数: {total_files}")
    print(f"  - Python 文件: {python_files}")
    print(f"  - YAML 配置: {yaml_files}")
    print(f"  - HTML 模板: {html_files}")
    print(f"  - CSS 样式: {css_files}")
    
    # 统计代码行数
    total_lines = 0
    for root, dirs, files in os.walk(project_root):
        dirs[:] = [d for d in dirs if d not in ['__pycache__', '.git']]
        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        lines = len(f.readlines())
                        total_lines += lines
                except:
                    pass
    
    print(f"\n代码总行数: {total_lines} 行")
    print(f"开发时间: 2025年1月6日")
    print(f"项目状态: ✅ 已完成")


def main():
    """主函数"""
    print_banner()
    
    print("\n✅ 项目已成功创建！\n")
    
    print("正在加载项目信息...\n")
    
    show_project_structure()
    show_data_flow()
    show_categories()
    show_sample_data()
    show_comparison()
    show_project_stats()
    show_next_steps()
    
    print("\n" + "=" * 70)
    print("📖 详细文档:")
    print("  - README.md: 完整版使用说明")
    print("  - SIMPLE_README.md: 简化版使用说明")
    print("  - SETUP_GUIDE.md: Python 环境配置指南")
    print("  - PROJECT_SUMMARY.md: 项目技术总结")
    print("=" * 70)
    
    print("\n💡 提示: 当前无法运行是因为缺少完整的 Python 环境")
    print("   请按照上述步骤安装 Python 后，即可运行此项目\n")


if __name__ == "__main__":
    main()
