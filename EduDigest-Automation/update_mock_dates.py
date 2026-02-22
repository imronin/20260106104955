#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
更新模拟数据日期脚本
将所有2023年的日期更新为2025-12-01至2026-01-06范围内的日期
版本: v2.1.0
更新日期: 2026-01-06
"""

import re
from pathlib import Path


def update_dates_in_file(file_path: str):
    """
    更新文件中的日期

    Args:
        file_path: 文件路径
    """
    # 日期映射表
    date_mapping = {
        '2023-12-28': '2025-12-28',
        '2023-12-20': '2025-12-20',
        '2023-12-22': '2025-12-22',
        '2023-12-18': '2025-12-18',
        '2023-12-17': '2025-12-17',
        '2023-12-19': '2025-12-19',
        '2023-12-16': '2025-12-16',
        '2023-12-15': '2025-12-15',
        '2023-12-14': '2025-12-14',
        '2023-12-13': '2025-12-13',
        '2023-12-12': '2025-12-12',
        '2023-12-11': '2025-12-11',
        '2023-12-10': '2025-12-10',
        '2023-12-09': '2025-12-09',
        '2023-12-08': '2025-12-08',
        '2023-12-07': '2025-12-07',
        '2023-12-06': '2025-12-06',
        '2023-12-05': '2025-12-05',
        '2023-12-04': '2025-12-04',
        '2023-12-03': '2025-12-03',
        '2023-12-02': '2025-12-02',
        '2023-12-01': '2025-12-01',
        '2023-11-30': '2026-01-05',
        '2023-11-29': '2026-01-04',
        '2023-11-28': '2026-01-03',
        '2023-11-27': '2026-01-02',
        '2023-11-26': '2026-01-01',
        '2023-11-25': '2025-12-31',
    }

    # 读取文件
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content

    # 替换所有日期
    for old_date, new_date in date_mapping.items():
        content = content.replace(old_date, new_date)

    # 如果有变化，写回文件
    if content != original_content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✓ 已更新: {file_path}")
        print(f"  替换了 {len(date_mapping)} 处日期")
    else:
        print(f"✓ 无需更新: {file_path}")


if __name__ == "__main__":
    print("=" * 70)
    print("更新模拟数据日期")
    print("=" * 70)
    print()

    # 定义要更新的文件列表
    files_to_update = [
        'simple_crawler.py',
        'quick_run.py',
    ]

    # 更新每个文件
    for file_name in files_to_update:
        file_path = Path(file_name)
        if file_path.exists():
            update_dates_in_file(str(file_path))
        else:
            print(f"✗ 文件不存在: {file_name}")

    print()
    print("=" * 70)
    print("日期更新完成！")
    print("=" * 70)
    print()
    print("注意：2025年11月的日期将被时间过滤功能过滤掉")
    print("保留的日期范围：2025-12-01 至 2026-01-06")
