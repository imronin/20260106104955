import sys, json, logging, traceback
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

print("=" * 60)
print("全球职业教育动态自动报告生成系统")
print("时间范围: 2025-10-10 至 2026-01-10（近三个月）")
print("=" * 60)
print()

try:
    from utils.config_loader import load_config
    from utils.logger import setup_logger
    from simple_crawler import SimpleCrawler
    from simple_processor import SimpleProcessor
    from simple_pdf_generator import SimplePDFGenerator

    print("[1/4] 加载配置...")
    config = load_config("config/settings.yaml")
    logger = setup_logger("final_run")
    print("✓ 配置加载完成")
    print()

    print("[2/4] 爬取数据（近三个月）...")
    crawler = SimpleCrawler(config, logger)
    raw_data = crawler.crawl_all()
    print(f"✓ 爬取完成: {len(raw_data.get('articles', []))} 篇")
    print()

    with open("data/raw_data.json", 'w', encoding='utf-8') as f:
        json.dump(raw_data, f, ensure_ascii=False, indent=2)

    print("[3/4] 处理数据...")
    processor = SimpleProcessor(config, logger)
    processed_data = processor.process(raw_data)
    print(f"✓ 处理完成")

    categories = processed_data.get('categories', {})
    for cat, arts in categories.items():
        print(f"  {cat}: {len(arts)} 篇")
    print()

    with open("data/structured_report.json", 'w', encoding='utf-8') as f:
        json.dump(processed_data, f, ensure_ascii=False, indent=2)

    print("[4/4] 生成PDF报告...")
    pdf_generator = SimplePDFGenerator(config, logger)
    pdf_path = pdf_generator.generate(processed_data)
    print(f"✓ PDF生成完成")
    print()

    print("=" * 60)
    print("运行统计")
    print("=" * 60)

    executive_summary = processed_data.get('executive_summary', {})
    key_metrics = executive_summary.get('key_metrics', {})

    print(f"总文章数：{key_metrics.get('total_articles', 0)}")
    print(f"国内文章：{key_metrics.get('domestic_articles', 0)}")
    print(f"国际文章：{key_metrics.get('international_articles', 0)}")
    print(f"国际占比：{key_metrics.get('international_ratio', '0%')}")
    print()

    recommended = processed_data.get('recommended_reading', [])
    print(f"好文导读：{len(recommended)} 篇")
    for i, article in enumerate(recommended, 1):
        print(f"  {i}. 《{article['title']}》 (评分: {article['quality_score']}分)")
    print()

    print("=" * 60)
    print("✓ 所有任务完成！")
    print("=" * 60)
    print(f"\nPDF报告: {pdf_path}")
    print("报告已准备就绪，可供校领导审阅！")
    print()

    # 自动打开PDF
    import os
    os.startfile(pdf_path)

except Exception as e:
    print(f"\n✗ 错误: {e}")
    traceback.print_exc()
    sys.exit(1)
