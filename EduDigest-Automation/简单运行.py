import sys, json, logging
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

print("开始运行...")

try:
    from utils.config_loader import load_config
    from utils.logger import setup_logger
    from simple_crawler import SimpleCrawler
    from simple_processor import SimpleProcessor
    from simple_pdf_generator import SimplePDFGenerator

    print("导入成功！")
    print("加载配置...")
    config = load_config("config/settings.yaml")
    logger = setup_logger("simple_run")

    print("爬取数据...")
    crawler = SimpleCrawler(config, logger)
    raw_data = crawler.crawl_all()
    print(f"爬取完成: {len(raw_data.get('articles', []))} 篇")

    with open("data/raw_data.json", 'w', encoding='utf-8') as f:
        json.dump(raw_data, f, ensure_ascii=False, indent=2)

    print("处理数据...")
    processor = SimpleProcessor(config, logger)
    processed_data = processor.process(raw_data)

    with open("data/structured_report.json", 'w', encoding='utf-8') as f:
        json.dump(processed_data, f, ensure_ascii=False, indent=2)

    print("生成PDF...")
    pdf_generator = SimplePDFGenerator(config, logger)
    pdf_path = pdf_generator.generate(processed_data)

    print(f"\n成功！PDF: {pdf_path}")

except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()

input("按回车退出...")
