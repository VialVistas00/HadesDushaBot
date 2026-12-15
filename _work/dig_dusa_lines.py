# -*- coding: utf-8 -*-
"""抽取杜莎（Dusa）在 Hades I 里的全部中文台词，作为 persona 语料锚点。"""
import csv, os, re, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

P = r'D:\数据文件\项目\Hades杜莎bot\hades-kb\raw\hades1\Subtitles\zh-CN\Dusa.csv'

rows = []
with open(P, encoding='utf-8-sig', newline='') as f:
    r = csv.reader(f)
    header = next(r)
    for row in r:
        if len(row) < 8:
            continue
        line = row[7].strip()
        if not line or line == 'Line':
            continue
        rows.append((row[3], line))

print(f'共 {len(rows)} 行台词\n')

# 全部打印，按原始顺序 —— persona 需要完整的说话直觉，不是抽样
for eid, t in rows:
    print(f'[{eid}] {t}')
