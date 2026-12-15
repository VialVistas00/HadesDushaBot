# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H1 = r'D:\hades-kb\raw\hades1'
fp = os.path.join(H1, 'Game', 'Text', 'zh-CN', 'HelpText.zh-CN.sjson')
lines = open(fp, encoding='utf-8', errors='replace').read().split('\n')
print(f'=== HelpText 5560-5800 (total {len(lines)}) ===')
for i in range(5559, min(len(lines), 5800)):
    print(f'{i+1:5d}| {lines[i]}')
