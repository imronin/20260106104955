#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试配置加载"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "EduDigest-Automation"))

try:
    from utils.config_loader import ConfigLoader
    print("导入 ConfigLoader 成功")
    
    # 测试加载配置
    config_loader = ConfigLoader("config")
    print(f"config_dir: {config_loader.config_dir}")
    
    settings = config_loader.load_settings()
    print(f"加载配置成功: {len(settings.get('keywords', []))} 个关键词")
    
except Exception as e:
    print(f"错误: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()