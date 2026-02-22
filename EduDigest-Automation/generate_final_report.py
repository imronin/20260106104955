#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
生成最终报告 - 不依赖图表生成，直接生成PDF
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
from simple_processor import SimpleProcessor
from simple_pdf_generator import SimplePDFGenerator


def main():
    """主程序"""
    print("=" * 60)
    print("全球职业教育动态自动报告生成系统 - 最终版")
    print("=" * 60)
    print()

    # 加载配置
    print("[初始化] 加载配置文件...")
    config = load_config("config/settings.yaml")
    print(f"✓ 配置加载完成")
    print()

    # 设置日志
    logger = setup_logger("final_report")
    logger.info("=" * 60)
    logger.info("开始生成最终报告")
    logger.info("=" * 60)

    # 加载原始数据
    raw_data_path = Path("data/raw_data.json")
    if raw_data_path.exists():
        print(f"[数据加载] 加载原始数据: {raw_data_path}")
        with open(raw_data_path, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        print(f"✓ 原始数据加载完成，共 {len(raw_data.get('articles', []))} 篇文章")
    else:
        print(f"[ERROR] 原始数据文件不存在: {raw_data_path}")
        print("请先运行 simple_main.py 生成原始数据")
        return None

    print()

    # 处理数据
    print("[数据处理] 开始处理数据...")
    logger.info("开始处理数据")
    processor = SimpleProcessor(config, logger)
    processed_data = processor.process(raw_data)

    # 统计信息
    categories = processed_data.get('categories', {})
    total_articles = sum(len(articles) for articles in categories.values())
    print(f"✓ 处理完成，共生成 {total_articles} 篇处理后的文章")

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

    # 生成PDF
    print("[PDF生成] 开始生成PDF报告...")
    logger.info("开始生成PDF报告")
    pdf_generator = SimplePDFGenerator(config, logger)
    pdf_path = pdf_generator.generate(processed_data)
    print(f"✓ PDF生成完成：{pdf_path}")
    logger.info(f"✓ PDF生成完成：{pdf_path}")
    print()

    # 显示统计信息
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
    print(f"  1. 处理数据: data/structured_report.json")
    print(f"  2. PDF报告: {pdf_path}")
    print(f"  3. 运行日志: logs/final_report.log")
    print()
    print("报告已包含:")
    print("  ✓ 封面和目录")
    print("  ✓ 执行摘要（关键数据、政策动态、案例亮点、国际趋势）")
    print("  ✓ 数据概览")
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
        if pdf_path:
            print(f"\n✓ 程序执行成功！PDF报告已生成：{pdf_path}")
        else:
            print(f"\n✗ 程序执行失败！")
    except Exception as e:
        print(f"\n✗ 程序执行失败：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
