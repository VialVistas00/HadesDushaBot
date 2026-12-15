# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H1 = r'D:\hades-kb\raw\hades1'
S = os.path.join(H1, 'Scripts')

# 1) ResourceData 里 ShrinePoints 定义
for fp in ('ResourceData.lua',):
    p = os.path.join(S, fp)
    if not os.path.isfile(p):
        print('no', p); continue
    lines = open(p, encoding='utf-8', errors='replace').read().split('\n')
    for i, l in enumerate(lines, 1):
        if 'ShrinePoints' in l or 'Heat' == l.strip().strip(','):
            print(f'{fp}:{i}| {l.strip()[:160]}')

print()
print('=== Game/ 目录 ===')
G = os.path.join(H1, 'Game')
for f in sorted(os.listdir(G)):
    print(' ', f, os.path.getsize(os.path.join(G, f)))

print()
print('=== 找中文文本表 ===')
for dirpath, dirnames, filenames in os.walk(H1):
    for fn in filenames:
        if 'zh' in fn.lower() or 'cn' in fn.lower() or 'Chinese' in fn:
            print(' ', os.path.relpath(os.path.join(dirpath, fn), H1), os.path.getsize(os.path.join(dirpath, fn)))
