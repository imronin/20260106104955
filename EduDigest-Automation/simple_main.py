#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
EduDigest-Automation 简化版主程序
使用简单依赖库实现核心功能
"""
import sys
import io

# 在Windows上设置控制台编码为UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils.config_loader import ConfigLoader
from utils.logger import Logger
from utils.data_models import Article

# 简化版模块
from simple_crawler import SimpleCrawler
from simple_processor import SimpleProcessor
from simple_pdf_generator import SimplePDFGenerator


class EduDigestSimple:
    """简化版职业教育动态报告生成器"""
    
    def __init__(self, config_dir=None):
        """初始化"""
        # 设置配置目录路径
        if config_dir is None:
            config_dir = project_root / "config"
        
        # 加载配置
        config_loader = ConfigLoader(config_dir)
        self.config = config_loader.load_settings()

        # 设置日志
        self.logger = Logger("edudigest_simple")
        self.logger.setup_file_handler("logs/simple_app.log")

        # 创建必要的目录
        self._create_directories()

        self.logger.info("=" * 60)
        self.logger.info("EduDigest-Automation Simplified Version Started")
        self.logger.info("=" * 60)
    
    def _create_directories(self):
        """创建必要的目录"""
        dirs = ["data", "output", "logs", "templates"]
        for d in dirs:
            dir_path = project_root / d
            dir_path.mkdir(exist_ok=True)
            self.logger.debug(f"确保目录存在: {dir_path}")
    
    def run(self):
        """运行完整流程"""
        try:
            # 步骤1: 数据抓取
            self.logger.info("\n" + "=" * 60)
            self.logger.info("Step 1: Crawl Data")
            self.logger.info("=" * 60)
            self.crawl_data()

            # Step 2: Process data
            self.logger.info("\n" + "=" * 60)
            self.logger.info("Step 2: Process Data")
            self.logger.info("=" * 60)
            self.process_data()

            # Step 3: Generate PDF
            self.logger.info("\n" + "=" * 60)
            self.logger.info("Step 3: Generate PDF")
            self.logger.info("=" * 60)
            self.generate_pdf()

            self.logger.info("\n" + "=" * 60)
            self.logger.info("[OK] All steps completed!")
            self.logger.info("=" * 60)
            
        except Exception as e:
            self.logger.error(f"运行失败: {e}", exc_info=True)
            raise
    
    def crawl_data(self):
        """抓取数据"""
        crawler = SimpleCrawler(self.config, self.logger)
        raw_data = crawler.crawl()
        
        # 保存原始数据
        output_path = project_root / "data/raw_data.json"
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(raw_data, f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"[OK] Raw data saved to: {output_path}")
        self.logger.info(f"[OK] Crawled {len(raw_data.get('articles', []))} articles")
        
        return raw_data
    
    def process_data(self):
        """处理数据"""
        processor = SimpleProcessor(self.config, self.logger)
        
        # 加载原始数据
        raw_data_path = project_root / "data/raw_data.json"
        with open(raw_data_path, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        # 处理数据
        structured_data = processor.process(raw_data)
        
        # 保存结构化数据
        output_path = project_root / "data/structured_report.json"
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(structured_data, f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"[OK] Structured data saved to: {output_path}")
        
        return structured_data
    
    def generate_pdf(self):
        """生成PDF报告"""
        generator = SimplePDFGenerator(self.config, self.logger)
        
        # 加载结构化数据
        data_path = project_root / "data/structured_report.json"
        with open(data_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 生成PDF
        output_path = generator.generate(data)
        
        self.logger.info(f"[OK] PDF report generated: {output_path}")
        return output_path


def main():
    """主入口"""
    try:
        app = EduDigestSimple()
        app.run()
        
        print("\n" + "=" * 60)
        print("[OK] Run completed successfully!")
        print("=" * 60)
        print("\n[FILES] Output files:")
        print("  - Raw data: data/raw_data.json")
        print("  - Structured data: data/structured_report.json")
        print("  - PDF report: output/Report_*.pdf")
        print("  - Log file: logs/simple_app.log")
        print("\nThank you for using EduDigest-Automation!")

    except Exception as e:
        print(f"\n[ERROR] Run failed: {e}")
        print("\nPlease check log file for details: logs/simple_app.log")
        sys.exit(1)


if __name__ == "__main__":
    main()
