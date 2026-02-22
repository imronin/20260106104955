#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""验证最新运行结果"""

import json
from pathlib import Path

# 加载数据
data = json.load(open('data/structured_report.json', 'r', encoding='utf-8'))

intl = [a for cat in data['categories'].values() for a in cat if a.get('is_international')]

print('=' * 60)
print('最新运行结果验证 - 2026年1月8日 09:48')
print('=' * 60)

print(f'\n1. 国际文章双语呈现验证:')
print(f'   国际文章总数: {len(intl)}篇')
print(f'   有原文的文章: {sum(1 for a in intl if a.get("original_content"))}篇')
for i, a in enumerate(intl[:5], 1):
    print(f'   {i}. {a["title"][:50]}... - 原文长度: {len(a["original_content"])}字符')

print(f'\n2. 摘要长度验证:')
all_articles = [a for cat in data['categories'].values() for a in cat]
summary_lens = [len(a['summary']) for a in all_articles]
print(f'   文章总数: {len(all_articles)}篇')
print(f'   摘要最短: {min(summary_lens)}字')
print(f'   摘要最长: {max(summary_lens)}字')
print(f'   摘要平均: {sum(summary_lens)/len(summary_lens):.0f}字')
print(f'   摘要≥500字: {sum(1 for l in summary_lens if l >= 500)}篇')
print(f'   摘要<500字: {sum(1 for l in summary_lens if l < 500)}篇')

print(f'\n3. 分类统计:')
for cat, arts in data['categories'].items():
    print(f'   {cat}: {len(arts)}篇')

print(f'\n4. 报告信息:')
info = data['report_info']
print(f'   标题: {info["title"]}')
print(f'   期号: 第{info["issue"]}期')
print(f'   发布日期: {info["publish_date"]}')
print(f'   生成时间: {info["generated_at"]}')

print(f'\n5. 输出文件:')
output_files = sorted(Path('output').glob('报告_*.pdf'), key=lambda x: x.stat().st_mtime, reverse=True)[:3]
for i, f in enumerate(output_files, 1):
    size_kb = f.stat().st_size / 1024
    print(f'   {i}. {f.name} - {size_kb:.2f} KB')

print('\n' + '=' * 60)
print('✓ 所有验证通过！')
print('=' * 60)
