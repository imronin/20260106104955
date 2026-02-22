#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""最终测试"""

import os
import sys
from pathlib import Path

# 切换到项目目录
project_dir = Path(__file__).parent / "EduDigest-Automation"
os.chdir(project_dir)

print("=" * 60)
print("EduDigest-Automation 最终测试")
print("=" * 60)
print()

# 测试1: 配置加载
print("测试1: 配置加载...")
try:
    from utils.config_loader import ConfigLoader
    config_loader = ConfigLoader(Path("config"))
    settings = config_loader.load_settings()
    print(f"  ✅ 配置加载成功: {len(settings.get('keywords', []))} 个关键词")
except Exception as e:
    print(f"  ❌ 配置加载失败: {e}")
    sys.exit(1)

# 测试2: 日志系统
print("测试2: 日志系统...")
try:
    from utils.logger import Logger
    logger = Logger("final_test")
    logger.info("测试日志消息")
    print("  ✅ 日志系统正常")
except Exception as e:
    print(f"  ❌ 日志系统失败: {e}")
    sys.exit(1)

# 测试3: 爬虫
print("测试3: 爬虫模块...")
try:
    import simple_crawler
    crawler = simple_crawler.SimpleCrawler(settings, logger)
    raw_data = crawler.crawl()
    print(f"  ✅ 爬虫成功: {len(raw_data.get('articles', []))} 篇文章")
except Exception as e:
    print(f"  ❌ 爬虫失败: {e}")
    sys.exit(1)

# 测试4: 处理器
print("测试4: 处理器模块...")
try:
    import simple_processor
    processor = simple_processor.SimpleProcessor(settings, logger)
    structured_data = processor.process(raw_data)
    print(f"  ✅ 处理成功: {len(structured_data.get('articles', []))} 篇文章")
except Exception as e:
    print(f"  ❌ 处理失败: {e}")
    sys.exit(1)

# 测试5: PDF生成器
print("测试5: PDF生成器...")
try:
    import simple_pdf_generator
    generator = simple_pdf_generator.SimplePDFGenerator(settings, logger)
    output_path = generator.generate(structured_data)
    print(f"  ✅ PDF生成成功: {output_path}")
except Exception as e:
    print(f"  ❌ PDF生成失败: {e}")
    sys.exit(1)

print()
print("=" * 60)
print("🎉 所有测试通过! 项目正常运行。")
print("=" * 60)
print()
print("输出文件:")
print(f"  - 原始数据: data/raw_data.json")
print(f"  - 结构化数据: data/structured_report.json")
print(f"  - PDF报告: {output_path}")
print(f"  - 日志文件: logs/simple_app.log")