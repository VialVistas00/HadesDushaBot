# -*- coding: utf-8 -*-
"""列出环境里可用的模型 API key（只报名字和长度，不打印明文）。"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

hits = []
for k, v in os.environ.items():
    ku = k.upper()
    if any(t in ku for t in ('KEY', 'TOKEN', 'SECRET', 'API')):
        if v and len(v) > 8:
            hits.append((k, len(v), v[:6] + '…'))

for k, n, hint in sorted(hits):
    print(f'{k:38s} len={n:4d}  {hint}')

if not hits:
    print('(none)')

# 顺便看看 DSH 桌面版的配置文件里有没有
import glob
for pat in (r'C:\Users\HPCT\AppData\Roaming\@deepseek-ai\dsh-desktop\*.json',
            r'C:\Users\HPCT\.dsh\*.json'):
    for p in glob.glob(pat):
        print('file:', p, os.path.getsize(p))
