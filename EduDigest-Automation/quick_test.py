#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""快速测试"""

import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("Step 1: Import modules...")

try:
    from utils.config_loader import ConfigLoader
    print("  [OK] ConfigLoader")
except Exception as e:
    print(f"  [FAIL] ConfigLoader: {e}")
    sys.exit(1)

try:
    from utils.logger import Logger
    print("  [OK] Logger")
except Exception as e:
    print(f"  [FAIL] Logger: {e}")
    sys.exit(1)

try:
    from utils.data_models import Article
    print("  [OK] Article model")
except Exception as e:
    print(f"  [FAIL] Article: {e}")
    sys.exit(1)

print("\nStep 2: Load configuration...")

try:
    config_loader = ConfigLoader("config")
    config = config_loader.load_settings()
    print(f"  [OK] Configuration loaded")
    print(f"  - Sources: {len(config.get('crawler', {}).get('sources', []))}")
    print(f"  - Keywords: {config.get('crawler', {}).get('keywords', [])}")
except Exception as e:
    print(f"  [FAIL] {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\nStep 3: Create directories...")

try:
    Path("data").mkdir(exist_ok=True)
    Path("output").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    print("  [OK] All directories created")
except Exception as e:
    print(f"  [FAIL] {e}")
    sys.exit(1)

print("\nStep 4: Import simplified modules...")

try:
    from simple_crawler import SimpleCrawler
    print("  [OK] SimpleCrawler")
except Exception as e:
    print(f"  [WARN] SimpleCrawler: {e}")

try:
    from simple_processor import SimpleProcessor
    print("  [OK] SimpleProcessor")
except Exception as e:
    print(f"  [WARN] SimpleProcessor: {e}")

try:
    from simple_pdf_generator import SimplePDFGenerator
    print("  [OK] SimplePDFGenerator")
except Exception as e:
    print(f"  [WARN] SimplePDFGenerator: {e}")

print("\n" + "=" * 60)
print("All basic tests passed!")
print("=" * 60)
