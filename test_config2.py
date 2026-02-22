#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试配置加载2"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent / "EduDigest-Automation"
sys.path.insert(0, str(project_root))

try:
    print(f"项目根目录: {project_root}")
    print(f"配置目录: {project_root / 'config'}")
    
    from utils.config_loader import ConfigLoader
    print("导入 ConfigLoader 成功")
    
    # 测试加载配置
    config_loader = ConfigLoader(project_root / "config")
    print(f"config_dir: {config_loader.config_dir}")
    print(f"settings.yaml 路径: {config_loader.config_dir / 'settings.yaml'}")
    print(f"文件存在: {(config_loader.config_dir / 'settings.yaml').exists()}")
    
    settings = config_loader.load_settings()
    print(f"加载配置成功: {len(settings.get('keywords', []))} 个关键词")
    
except Exception as e:
    print(f"错误: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()