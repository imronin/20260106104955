#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""调试运行脚本"""

import sys
import traceback
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("=" * 70)
print("EduDigest-Automation 调试运行")
print("=" * 70)
print()

try:
    print("[Step 1] 导入基础模块...")
    from utils.config_loader import ConfigLoader
    from utils.logger import Logger
    from utils.data_models import Article
    print("  [OK] 基础模块导入成功")
    print()

    print("[Step 2] 加载配置...")
    config_loader = ConfigLoader("config")
    config = config_loader.load_settings()
    print(f"  [OK] 配置加载成功")
    print(f"  - 数据源: {len(config.get('crawler', {}).get('sources', []))} 个")
    print(f"  - 关键词: {config.get('crawler', {}).get('keywords', [])}")
    print()

    print("[Step 3] 导入简化版模块...")
    from simple_crawler import SimpleCrawler
    from simple_processor import SimpleProcessor
    from simple_pdf_generator import SimplePDFGenerator
    print("  [OK] 简化版模块导入成功")
    print()

    print("[Step 4] 创建目录...")
    Path("data").mkdir(exist_ok=True)
    Path("output").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    print("  [OK] 目录创建成功")
    print()

    print("[Step 5] 初始化日志...")
    logger = Logger("edudigest_simple")
    logger.setup_file_handler("logs/simple_app.log")
    print("  [OK] 日志初始化成功")
    print()

    print("[Step 6] 创建爬虫...")
    crawler = SimpleCrawler(config, logger)
    print("  [OK] 爬虫创建成功")
    print()

    print("[Step 7] 爬取数据...")
    raw_data = crawler.crawl()
    print(f"  [OK] 数据爬取成功，共 {len(raw_data.get('articles', []))} 篇文章")
    print()

    print("[Step 8] 保存原始数据...")
    import json
    with open("data/raw_data.json", 'w', encoding='utf-8') as f:
        json.dump(raw_data, f, ensure_ascii=False, indent=2)
    print("  [OK] 原始数据已保存到 data/raw_data.json")
    print()

    print("[Step 9] 处理数据...")
    processor = SimpleProcessor(config, logger)
    processed_data = processor.process(raw_data)
    print(f"  [OK] 数据处理成功")
    print()

    print("[Step 10] 保存处理后的数据...")
    with open("data/structured_report.json", 'w', encoding='utf-8') as f:
        json.dump(processed_data, f, ensure_ascii=False, indent=2)
    print("  [OK] 处理后的数据已保存到 data/structured_report.json")
    print()

    print("[Step 11] 生成 PDF...")
    generator = SimplePDFGenerator(config, logger)
    pdf_path = generator.generate(processed_data)
    print(f"  [OK] PDF 已生成: {pdf_path}")
    print()

    print("=" * 70)
    print("所有步骤执行成功！")
    print("=" * 70)
    print()
    print("生成的文件:")
    print("  - data/raw_data.json")
    print("  - data/structured_report.json")
    print(f"  - {pdf_path}")
    print("  - logs/simple_app.log")
    print()
    print("=" * 70)

except Exception as e:
    print()
    print("=" * 70)
    print("运行失败！")
    print("=" * 70)
    print()
    print(f"错误类型: {type(e).__name__}")
    print(f"错误信息: {e}")
    print()
    print("详细错误信息:")
    print("-" * 70)
    traceback.print_exc()
    print("-" * 70)
    print()
    print("请将上述错误信息发送给技术支持")
    print("=" * 70)
    sys.exit(1)
