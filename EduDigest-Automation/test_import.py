#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试导入"""

print("开始测试导入...")

try:
    import sys
    print("[OK] sys")

    import json
    print("[OK] json")

    import os
    print("[OK] os")

    from pathlib import Path
    print("[OK] pathlib")

    # 测试项目模块导入
    project_root = Path(__file__).parent
    sys.path.insert(0, str(project_root))

    try:
        from utils.config_loader import load_config
        print("[OK] utils.config_loader")
    except Exception as e:
        print(f"[FAIL] utils.config_loader: {e}")

    try:
        from utils.logger import setup_logger
        print("[OK] utils.logger")
    except Exception as e:
        print(f"[FAIL] utils.logger: {e}")

    try:
        from utils.data_models import Article, Category, SourceIndex
        print("[OK] utils.data_models")
    except Exception as e:
        print(f"[FAIL] utils.data_models: {e}")

    try:
        import requests
        print("[OK] requests")
    except Exception as e:
        print(f"[FAIL] requests: {e}")

    try:
        import yaml
        print("[OK] yaml")
    except Exception as e:
        print(f"[FAIL] yaml: {e}")

    try:
        import reportlab
        print("[OK] reportlab")
    except Exception as e:
        print(f"[FAIL] reportlab: {e}")

    try:
        from dateutil import parser
        print("[OK] dateutil")
    except Exception as e:
        print(f"[FAIL] dateutil: {e}")

    print("\n所有导入测试完成！")

except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
