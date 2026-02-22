#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""简化的测试脚本"""

import sys
import json
import os
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("=" * 60)
print("EduDigest-Automation 简化测试运行")
print("=" * 60)

# 测试 1: 创建目录
print("\n[1/5] 创建必要的目录...")
dirs = ["data", "output", "logs"]
for d in dirs:
    Path(d).mkdir(exist_ok=True)
    print(f"  [OK] {d}/")

# 测试 2: 加载配置
print("\n[2/5] 加载配置...")
try:
    from utils.config_loader import ConfigLoader
    config_loader = ConfigLoader("config")
    config = config_loader.load_settings()
    print(f"  [OK] 配置加载成功")
    print(f"  - 数据源数量: {len(config.get('crawler', {}).get('sources', []))}")
    print(f"  - 关键词数量: {len(config.get('crawler', {}).get('keywords', []))}")
except Exception as e:
    print(f"  [FAIL] {e}")
    sys.exit(1)

# 测试 3: 生成模拟数据
print("\n[3/5] 生成模拟数据...")
mock_data = {
    "crawl_time": "2026-01-06T10:30:00",
    "time_range": {
        "start": "2025-12-01",
        "end": "2026-01-06"
    },
    "articles": [
        {
            "title": "测试文章",
            "content": "这是一篇测试文章的内容。",
            "publish_date": "2025-12-15",
            "source": "测试来源",
            "url": "https://example.com/test",
            "category_hint": "policy"
        }
    ]
}

# 保存原始数据
raw_data_path = "data/raw_data.json"
with open(raw_data_path, 'w', encoding='utf-8') as f:
    json.dump(mock_data, f, ensure_ascii=False, indent=2)
print(f"  [OK] 模拟数据已保存到: {raw_data_path}")

# 测试 4: 处理数据
print("\n[4/5] 处理数据...")
try:
    from simple_processor import SimpleProcessor
    processor = SimpleProcessor(config, None)
    processed_data = processor.process(mock_data)

    # 保存处理后的数据
    structured_path = "data/structured_report.json"
    with open(structured_path, 'w', encoding='utf-8') as f:
        json.dump(processed_data, f, ensure_ascii=False, indent=2)
    print(f"  [OK] 数据处理完成")
    print(f"  [OK] 处理后的数据已保存到: {structured_path}")
except Exception as e:
    print(f"  [FAIL] {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试 5: 生成 PDF
print("\n[5/5] 生成 PDF...")
try:
    from simple_pdf_generator import SimplePDFGenerator
    generator = SimplePDFGenerator(config, None)
    pdf_path = generator.generate(processed_data)
    print(f"  [OK] PDF 已生成: {pdf_path}")
except Exception as e:
    print(f"  [WARN] PDF 生成失败: {e}")
    print(f"  注意: PDF 生成可能需要中文字体")
    import traceback
    traceback.print_exc()

# 总结
print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)
print("\n生成的文件:")
print(f"  - {raw_data_path}")
print(f"  - {structured_path}")
print(f"  - output/*.pdf (如果生成成功)")
print("\n" + "=" * 60)
