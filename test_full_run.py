#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试完整运行"""

import os
import sys
from pathlib import Path

# 切换到项目目录
project_dir = Path(__file__).parent / "EduDigest-Automation"
os.chdir(project_dir)
print(f"工作目录: {os.getcwd()}")

# 设置编码（以防万一）
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

try:
    import simple_main
    print("导入 simple_main 成功")
    print("开始运行完整流程...")
    simple_main.main()
    print("\n✅ 完整流程测试通过!")
    
except Exception as e:
    print(f"\n❌ 完整流程测试失败: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)