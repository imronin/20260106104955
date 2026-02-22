#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""捕获错误到文件"""

import sys
import traceback
from pathlib import Path
from datetime import datetime

# 设置项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 创建错误日志
error_log_path = project_root / "error_log.txt"
error_log_path.touch(exist_ok=True)

with open(error_log_path, 'a', encoding='utf-8') as f:
    f.write("\n" + "=" * 70 + "\n")
    f.write(f"运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    f.write("=" * 70 + "\n\n")

    try:
        print("开始运行 simple_main.py...")
        f.write("尝试运行 simple_main.py...\n\n")

        # 导入并运行
        import simple_main
        simple_main.main()

        f.write("\n[SUCCESS] 程序运行成功\n")
        print("[SUCCESS] 程序运行成功")

    except Exception as e:
        f.write(f"\n[ERROR] 运行失败\n")
        f.write(f"错误类型: {type(e).__name__}\n")
        f.write(f"错误信息: {e}\n\n")
        f.write("完整错误堆栈:\n")
        f.write(traceback.format_exc())
        f.write("\n" + "=" * 70 + "\n")

        print(f"\n[ERROR] {type(e).__name__}: {e}")
        print(f"\n错误详情已保存到: {error_log_path}")

print(f"\n错误日志: {error_log_path}")
