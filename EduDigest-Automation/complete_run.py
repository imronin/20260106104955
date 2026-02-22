#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
完整运行脚本 - 整合所有模块生成完整的报告
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from utils.config_loader import load_config
from utils.logger import setup_logger
from simple_crawler import SimpleCrawler
from simple_processor import SimpleProcessor
from charts_generator import ChartsGenerator
from simple_pdf_generator import SimplePDFGenerator


def main():
    """主程序"""
    print("=" * 60)
    print("全球职业教育动态自动报告生成系统 - 完整版")
    print("=" * 60)
    print()

    # 加载配置
    print("[初始化] 加载配置文件...")
    config = load_config("config/settings.yaml")
    print(f"✓ 配置加载完成")
    print()

    # 设置日志
    logger = setup_logger("complete_run")
    logger.info("=" * 60)
    logger.info("开始运行完整流程")
    logger.info("=" * 60)

    # 步骤1：爬取数据
    print("[步骤1/5] 开始爬取数据...")
    logger.info("步骤1：开始爬取数据")
    crawler = SimpleCrawler(config, logger)
    raw_data = crawler.crawl_all()
    print(f"✓ 爬取完成，共获取 {len(raw_data.get('articles', []))} 篇文章")
    logger.info(f"✓ 爬取完成，共获取 {len(raw_data.get('articles', []))} 篇文章")

    # 保存原始数据
    raw_data_path = Path("data/raw_data.json")
    raw_data_path.parent.mkdir(exist_ok=True)
    with open(raw_data_path, 'w', encoding='utf-8') as f:
        json.dump(raw_data, f, ensure_ascii=False, indent=2)
    print(f"✓ 原始数据已保存至 {raw_data_path}")
    print()

    # 步骤2：处理数据
    print("[步骤2/5] 开始处理数据...")
    logger.info("步骤2：开始处理数据")
    processor = SimpleProcessor(config, logger)
    processed_data = processor.process(raw_data)

    # 统计信息
    categories = processed_data.get('categories', {})
    total_articles = sum(len(articles) for articles in categories.values())
    print(f"✓ 处理完成，共生成 {total_articles} 篇处理后的文章")
    logger.info(f"✓ 处理完成，共生成 {total_articles} 篇处理后的文章")

    # 显示分类统计
    print("\n分类统计:")
    for cat, arts in categories.items():
        print(f"  {cat}: {len(arts)} 篇")
        logger.info(f"  {cat}: {len(arts)} 篇")
    print()

    # 保存处理后的数据
    processed_data_path = Path("data/structured_report.json")
    with open(processed_data_path, 'w', encoding='utf-8') as f:
        json.dump(processed_data, f, ensure_ascii=False, indent=2)
    print(f"✓ 处理后的数据已保存至 {processed_data_path}")
    print()

    # 步骤3：生成图表
    print("[步骤3/5] 开始生成数据图表...")
    logger.info("步骤3：开始生成数据图表")
    charts_generator = ChartsGenerator(output_dir='charts')
    chart_paths = charts_generator.generate_charts(processed_data)
    print(f"✓ 图表生成完成，共生成 {len(chart_paths)} 个图表")
    for chart_name, chart_path in chart_paths.items():
        print(f"  - {chart_name}: {chart_path}")
    logger.info(f"✓ 图表生成完成，共生成 {len(chart_paths)} 个图表")
    print()

    # 步骤4：生成PDF
    print("[步骤4/5] 开始生成PDF报告...")
    logger.info("步骤4：开始生成PDF报告")
    pdf_generator = SimplePDFGenerator(config, logger)
    pdf_path = pdf_generator.generate(processed_data)
    print(f"✓ PDF生成完成：{pdf_path}")
    logger.info(f"✓ PDF生成完成：{pdf_path}")
    print()

    # 步骤5：显示统计信息
    print("[步骤5/5] 生成运行统计报告")
    logger.info("步骤5：生成运行统计报告")
    print()
    print("=" * 60)
    print("运行统计")
    print("=" * 60)

    # 关键指标
    executive_summary = processed_data.get('executive_summary', {})
    key_metrics = executive_summary.get('key_metrics', {})

    print(f"总文章数：{key_metrics.get('total_articles', 0)}")
    print(f"国内文章：{key_metrics.get('domestic_articles', 0)}")
    print(f"国际文章：{key_metrics.get('international_articles', 0)}")
    print(f"国际占比：{key_metrics.get('international_ratio', '0%')}")
    print()

    # 栏目分布
    print("栏目分布:")
    for cat, arts in categories.items():
        print(f"  {cat}: {len(arts)} 篇")
    print()

    # 好文导读
    recommended = processed_data.get('recommended_reading', [])
    print(f"好文导读：{len(recommended)} 篇")
    for i, article in enumerate(recommended, 1):
        print(f"  {i}. 《{article['title']}》 (评分: {article['quality_score']}分)")
    print()

    # 执行摘要
    print("执行摘要要点:")
    policy_summary = executive_summary.get('policy_summary', [])
    case_highlights = executive_summary.get('case_highlights', [])
    international_trends = executive_summary.get('international_trends', [])

    print(f"  - 政策动态：{len(policy_summary)} 条")
    print(f"  - 案例亮点：{len(case_highlights)} 个")
    print(f"  - 国际趋势：{len(international_trends)} 条")
    print()

    print("=" * 60)
    print("✓ 所有任务完成！")
    print("=" * 60)
    print()
    print("输出文件:")
    print(f"  1. 原始数据: data/raw_data.json")
    print(f"  2. 处理数据: data/structured_report.json")
    print(f"  3. 数据图表: charts/ (7个核心图表)")
    print(f"  4. PDF报告: {pdf_path}")
    print(f"  5. 运行日志: logs/complete_run.log")
    print()
    print("您可以查看生成的PDF报告，报告已包含:")
    print("  ✓ 封面和目录")
    print("  ✓ 执行摘要（关键数据、政策动态、案例亮点、国际趋势）")
    print("  ✓ 数据概览（7个核心图表的说明）")
    print("  ✓ 六大栏目的详细内容")
    print("  ✓ 好文导读（深度分析 + 决策建议）")
    print("  ✓ 参考文献")
    print()
    print("报告已准备就绪，可供校领导审阅！")
    print()

    logger.info("=" * 60)
    logger.info("所有任务完成")
    logger.info("=" * 60)

    return pdf_path


if __name__ == "__main__":
    try:
        pdf_path = main()
        print(f"\n✓ 程序执行成功！PDF报告已生成：{pdf_path}")
    except Exception as e:
        print(f"\n✗ 程序执行失败：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
