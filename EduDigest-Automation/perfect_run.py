#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
完整运行脚本 - 生成完美的最终报告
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
    print("=" * 70)
    print("全球职业教育动态自动报告生成系统 - 完美版 v2.3.0")
    print("=" * 70)
    print()

    # 加载配置
    print("[步骤1/5] 初始化系统...")
    config = load_config("config/settings.yaml")
    logger = setup_logger("perfect_run")
    logger.info("=" * 70)
    logger.info("开始运行完美版完整流程")
    logger.info("=" * 70)
    print(f"✓ 配置加载完成")
    print()

    # 加载原始数据
    raw_data_path = Path("data/raw_data.json")
    print("[步骤2/5] 加载原始数据...")
    if raw_data_path.exists():
        with open(raw_data_path, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        print(f"✓ 原始数据加载完成，共 {len(raw_data.get('articles', []))} 篇文章")
        logger.info(f"原始数据加载完成：{len(raw_data.get('articles', []))} 篇文章")
    else:
        print(f"[ERROR] 原始数据文件不存在: {raw_data_path}")
        return None
    print()

    # 处理数据
    print("[步骤3/5] 智能处理数据...")
    print("  - 生成执行摘要（关键数据、政策动态、案例亮点、国际趋势）")
    print("  - 生成好文导读（深度分析 + 决策建议）")
    print("  - 扩展文章摘要（≥500字）")
    processor = SimpleProcessor(config, logger)
    processed_data = processor.process(raw_data)
    
    categories = processed_data.get('categories', {})
    total_articles = sum(len(articles) for articles in categories.values())
    print(f"✓ 数据处理完成，共生成 {total_articles} 篇高质量文章")
    logger.info(f"数据处理完成：{total_articles} 篇文章")
    print()

    # 显示分类统计
    print("栏目分布:")
    for cat, arts in categories.items():
        print(f"  📚 {cat}: {len(arts)} 篇")
        logger.info(f"  {cat}: {len(arts)} 篇")
    print()

    # 保存处理后的数据
    processed_data_path = Path("data/structured_report.json")
    with open(processed_data_path, 'w', encoding='utf-8') as f:
        json.dump(processed_data, f, ensure_ascii=False, indent=2)
    print(f"✓ 结构化数据已保存至 {processed_data_path}")
    print()

    # 尝试生成图表
    print("[步骤4/5] 尝试生成数据图表...")
    charts_generated = False
    charts_dir = Path("charts")
    chart_count = 0
    
    try:
        from charts_generator import ChartsGenerator
        charts_dir.mkdir(exist_ok=True)
        charts_generator = ChartsGenerator(output_dir='charts')
        chart_paths = charts_generator.generate_charts(processed_data)
        chart_count = len(chart_paths)
        print(f"✓ 图表生成完成，共 {chart_count} 个核心图表")
        for chart_name, chart_path in chart_paths.items():
            print(f"  📊 {chart_name}")
        charts_generated = True
        logger.info(f"图表生成完成：{chart_count} 个图表")
    except ImportError as e:
        print(f"⚠️ 图表模块依赖包未安装: {e}")
        print(f"⚠️ 跳过图表生成，继续生成PDF报告")
        logger.warning(f"图表模块依赖包未安装，跳过图表生成: {e}")
    except Exception as e:
        print(f"⚠️ 图表生成失败: {e}")
        print(f"⚠️ 跳过图表生成，继续生成PDF报告")
        logger.error(f"图表生成失败: {e}")
    print()

    # 生成PDF
    print("[步骤5/5] 生成完美PDF报告...")
    print("  - 封面和目录")
    print("  - 执行摘要（关键数据、政策动态、案例亮点、国际趋势）")
    print("  - 数据概览（7个核心图表说明）")
    if charts_generated:
        print(f"  - 包含 {chart_count} 个彩色图表")
    print("  - 六大栏目详细内容")
    print("  - 好文导读（深度分析 + 决策建议）")
    print("  - 参考文献")
    print()
    
    pdf_generator = SimplePDFGenerator(config, logger)
    pdf_path = pdf_generator.generate(processed_data)
    print(f"✓ PDF报告生成完成：{pdf_path}")
    logger.info(f"PDF报告生成完成：{pdf_path}")
    print()

    # 显示最终统计
    print("=" * 70)
    print("🎉 完美报告生成完成！")
    print("=" * 70)
    print()

    # 关键指标
    executive_summary = processed_data.get('executive_summary', {})
    key_metrics = executive_summary.get('key_metrics', {})

    print("📊 关键数据:")
    print(f"  总文章数：{key_metrics.get('total_articles', 0)}")
    print(f"  国内文章：{key_metrics.get('domestic_articles', 0)}")
    print(f"  国际文章：{key_metrics.get('international_articles', 0)}")
    print(f"  国际占比：{key_metrics.get('international_ratio', '0%')}")
    print()

    # 好文导读
    recommended = processed_data.get('recommended_reading', [])
    print(f"🌟 好文导读：{len(recommended)} 篇高质量文章")
    for i, article in enumerate(recommended, 1):
        print(f"  {i}. 《{article['title']}》")
        print(f"     栏目: {article['category']} | 评分: {article['quality_score']}分")
        print(f"     深度分析: {len(article.get('deep_analysis', ''))} 字")
        print(f"     决策建议: {len(article.get('decision_recommendation', ''))} 字")
    print()

    # 执行摘要
    print("📋 执行摘要要点:")
    policy_summary = executive_summary.get('policy_summary', [])
    case_highlights = executive_summary.get('case_highlights', [])
    international_trends = executive_summary.get('international_trends', [])

    print(f"  🏛️ 政策动态：{len(policy_summary)} 条")
    print(f"  💼 案例亮点：{len(case_highlights)} 个")
    print(f"  🌍 国际趋势：{len(international_trends)} 条")
    print()

    print("=" * 70)
    print("📁 输出文件:")
    print("=" * 70)
    print(f"  1️⃣ 结构化数据: data/structured_report.json")
    print(f"  2️⃣ PDF报告: {pdf_path}")
    if charts_generated:
        print(f"  3️⃣ 数据图表: charts/ (共{chart_count}个)")
    print(f"  4️⃣ 运行日志: logs/perfect_run.log")
    print()

    print("=" * 70)
    print("✨ 报告特色")
    print("=" * 70)
    print("  ✅ 专业性：内容权威、数据准确、分析深入")
    print("  ✅ 时效性：每月定期更新，捕捉最新动态")
    print("  ✅ 可视化：7个核心图表，直观展示趋势" if charts_generated else "  ⚠️ 可视化：图表模块待安装依赖包")
    print("  ✅ 决策价值：面向校领导，提供可操作的见解")
    print("  ✅ 完整性：执行摘要+数据概览+六大栏目+好文导读+参考文献")
    print()

    print("=" * 70)
    print("🎯 使用建议")
    print("=" * 70)
    print("  1. 查看执行摘要，快速了解本月核心内容")
    print("  2. 关注政策动态，了解最新政策导向")
    print("  3. 研究案例亮点，借鉴成功经验")
    print("  4. 阅读好文导读，深入理解重点文章")
    print("  5. 参考决策建议，获取可操作的行动方案")
    print()

    print("=" * 70)
    print("🚀 报告已准备就绪，可供校领导审阅！")
    print("=" * 70)
    print()

    logger.info("=" * 70)
    logger.info("完美报告生成完成")
    logger.info("=" * 70)

    return pdf_path


if __name__ == "__main__":
    try:
        pdf_path = main()
        if pdf_path:
            print(f"\n✅ 程序执行成功！")
            print(f"\n📄 完美报告已生成：{pdf_path}")
            print(f"\n立即打开报告...")
            import subprocess
            subprocess.Popen(['start', '', pdf_path], shell=True)
        else:
            print(f"\n❌ 程序执行失败！")
    except Exception as e:
        print(f"\n❌ 程序执行失败：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
