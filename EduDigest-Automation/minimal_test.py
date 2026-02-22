#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""最小化测试"""

import sys
import os
from pathlib import Path

# 设置项目路径
project_root = Path(__file__).parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))

print("Project root:", project_root)
print("Current directory:", os.getcwd())

# 测试导入
print("\n=== Testing imports ===")
try:
    from utils.config_loader import ConfigLoader
    print("[OK] ConfigLoader")
except Exception as e:
    print(f"[FAIL] ConfigLoader: {e}")
    sys.exit(1)

try:
    from utils.logger import Logger
    print("[OK] Logger")
except Exception as e:
    print(f"[FAIL] Logger: {e}")
    sys.exit(1)

# 测试配置加载
print("\n=== Testing config ===")
try:
    config_loader = ConfigLoader("config")
    config = config_loader.load_settings()
    print(f"[OK] Config loaded")
    print(f"Sources: {len(config.get('crawler', {}).get('sources', []))}")
    print(f"Keywords: {config.get('crawler', {}).get('keywords', [])}")
except Exception as e:
    print(f"[FAIL] Config: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试目录创建
print("\n=== Testing directories ===")
try:
    for d in ["data", "output", "logs"]:
        Path(d).mkdir(exist_ok=True)
        print(f"[OK] {d}/")
except Exception as e:
    print(f"[FAIL] Directories: {e}")
    sys.exit(1)

# 测试简化版模块导入
print("\n=== Testing simplified modules ===")
try:
    from simple_crawler import SimpleCrawler
    print("[OK] SimpleCrawler")
except Exception as e:
    print(f"[WARN] SimpleCrawler: {e}")
    import traceback
    traceback.print_exc()

try:
    from simple_processor import SimpleProcessor
    print("[OK] SimpleProcessor")
except Exception as e:
    print(f"[WARN] SimpleProcessor: {e}")
    import traceback
    traceback.print_exc()

try:
    from simple_pdf_generator import SimplePDFGenerator
    print("[OK] SimplePDFGenerator")
except Exception as e:
    print(f"[WARN] SimplePDFGenerator: {e}")
    import traceback
    traceback.print_exc()

print("\n=== All tests completed ===")
