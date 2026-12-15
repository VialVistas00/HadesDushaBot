# -*- coding: utf-8 -*-
import os

p = r'C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml'
txt = open(p, encoding='utf-8', errors='replace').read()
lines = txt.splitlines()

print('total lines:', len(lines))
print('\n--- env-like lines ---')
for i, l in enumerate(lines):
    ls = l.strip()
    if any(k in ls for k in ('TOKEN', 'API', 'env', 'ENV')) and '=' not in ls[:0]:
        print(f'{i+1:4d}: {l[:170]}')

print('\n--- block around mcp-hades-kb (60 lines before) ---')
idx = next((i for i, l in enumerate(lines) if 'mcp-hades-kb' in l), None)
if idx is not None:
    for l in lines[max(0, idx - 45):idx + 16]:
        print(l[:170])

print('\n--- start.bat ---')
for bp in (r'C:\qq-bridge\start.bat',):
    if os.path.exists(bp):
        print(open(bp, encoding='utf-8', errors='replace').read()[:1500])
