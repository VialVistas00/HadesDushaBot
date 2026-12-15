# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

S = r'D:\hades-kb\raw\hades2\Scripts'

print('=== RoomDataC.lua: 所有 Boss 房 / 关键 probability 字段 ===')
p = os.path.join(S, 'RoomDataC.lua')
lines = open(p, encoding='utf-8', errors='replace').read().split('\n')
print('  文件行数', len(lines))
cur = None
for i, l in enumerate(lines):
    m = re.match(r'^\t(\w+)\s*=\s*$', l)
    if m:
        cur = m.group(1)
    if re.search(r'Boss|Requirement|Chance|Force|Depth', l) and l.strip():
        print(f'{i+1:5d}| [{cur}] {l.strip()[:130]}')

print()
print('=== C_Boss01 完整块（含 requirements）===')
start = None
for i, l in enumerate(lines):
    if re.match(r'^\tC_Boss01\s*=\s*$', l):
        start = i
        break
if start is not None:
    for i in range(start, min(len(lines), start + 110)):
        print(f'{i+1:5d}| {lines[i][:150]}')
