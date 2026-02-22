#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试导入依赖包
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 60)
print("测试导入依赖包")
print("=" * 60)
print()

# 测试标准库
print("1. 测试标准库...")
try:
    import json
    import logging
    from datetime import datetime
    print("  ✓ 标准库导入成功")
except Exception as e:
    print(f"  ✗ 标准库导入失败: {e}")
print()

# 测试第三方库
print("2. 测试第三方库...")
try:
    import yaml
    print("  ✓ pyyaml 导入成功")
except ImportError:
    print("  ✗ pyyaml 未安装，请运行: pip install pyyaml")

try:
    import requests
    print("  ✓ requests 导入成功")
except ImportError:
    print("  ✗ requests 未安装，请运行: pip install requests")

try:
    from reportlab.lib.pagesizes import A4
    print("  ✓ reportlab 导入成功")
except ImportError:
    print("  ✗ reportlab 未安装，请运行: pip install reportlab")

try:
    import matplotlib
    print("  ✓ matplotlib 导入成功")
except ImportError:
    print("  ✗ matplotlib 未安装，请运行: pip install matplotlib")

try:
    import seaborn
    print("  ✓ seaborn 导入成功")
except ImportError:
    print("  ✗ seaborn 未安装，请运行: pip install seaborn")

try:
    from wordcloud import WordCloud
    print("  ✓ wordcloud 导入成功")
except ImportError:
    print("  ✗ wordcloud 未安装，请运行: pip install wordcloud")

try:
    import pandas as pd
    print("  ✓ pandas 导入成功")
except ImportError:
    print("  ✗ pandas 未安装，请运行: pip install pandas")

try:
    import numpy as np
    print("  ✓ numpy 导入成功")
except ImportError:
    print("  ✗ numpy 未安装，请运行: pip install numpy")

print()

# 测试项目模块
print("3. 测试项目模块...")
try:
    from utils.config_loader import load_config
    from utils.logger import setup_logger
    print("  ✓ utils 模块导入成功")
except Exception as e:
    print(f"  ✗ utils 模块导入失败: {e}")

try:
    from simple_crawler import SimpleCrawler
    print("  ✓ simple_crawler 模块导入成功")
except Exception as e:
    print(f"  ✗ simple_crawler 模块导入失败: {e}")

try:
    from simple_processor import SimpleProcessor
    print("  ✓ simple_processor 模块导入成功")
except Exception as e:
    print(f"  ✗ simple_processor 模块导入失败: {e}")

try:
    from charts_generator import ChartsGenerator
    print("  ✓ charts_generator 模块导入成功")
except Exception as e:
    print(f"  ✗ charts_generator 模块导入失败: {e}")

try:
    from simple_pdf_generator import SimplePDFGenerator
    print("  ✓ simple_pdf_generator 模块导入成功")
except Exception as e:
    print(f"  ✗ simple_pdf_generator 模块导入失败: {e}")

print()
print("=" * 60)
print("测试完成")
print("=" * 60)
