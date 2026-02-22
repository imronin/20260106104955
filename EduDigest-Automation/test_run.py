#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试运行"""

import sys
import os
from pathlib import Path

# 设置工作目录到当前文件所在目录
os.chdir(Path(__file__).parent)

print(f"当前工作目录: {os.getcwd()}")
print(f"配置文件路径: {Path('config/settings.yaml').absolute()}")
print(f"配置文件存在: {Path('config/settings.yaml').exists()}")

try:
    import simple_main
    print("导入 simple_main 成功")
    simple_main.main()
except Exception as e:
    print(f"错误: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()