#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""调试测试"""

import os
import sys
from pathlib import Path

# 设置工作目录到当前文件所在目录
os.chdir(Path(__file__).parent)
print(f"工作目录: {os.getcwd()}")

# 设置编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

try:
    # 测试导入
    from utils.config_loader import ConfigLoader
    from utils.logger import Logger
    import simple_crawler
    import simple_processor
    import simple_pdf_generator
    
    print("✅ 所有模块导入成功")
    
    # 测试配置加载
    config_loader = ConfigLoader(Path("config"))
    settings = config_loader.load_settings()
    print(f"✅ 配置加载成功: {len(settings.get('keywords', []))} 个关键词")
    
    # 测试日志
    logger = Logger("test")
    logger.info("测试日志消息")
    print("✅ 日志系统正常")
    
    # 测试爬虫
    crawler = simple_crawler.SimpleCrawler(settings, logger)
    raw_data = crawler.crawl()
    print(f"✅ 爬虫成功: {len(raw_data.get('articles', []))} 篇文章")
    
    # 测试处理器
    processor = simple_processor.SimpleProcessor(settings, logger)
    structured_data = processor.process(raw_data)
    print(f"✅ 处理成功: {len(structured_data.get('articles', []))} 篇文章")
    
    # 测试PDF生成器
    generator = simple_pdf_generator.SimplePDFGenerator(settings, logger)
    output_path = generator.generate(structured_data)
    print(f"✅ PDF生成成功: {output_path}")
    
    print("\n🎉 所有测试通过!")
    
except Exception as e:
    print(f"❌ 错误: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()