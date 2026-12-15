# -*- coding: utf-8 -*-
import os, io, sys, re, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print('=== 谁引用 C_Boss01 ===')
S = r'D:\hades-kb\raw\hades2\Scripts'
for fn in sorted(os.listdir(S)):
    if not fn.endswith('.lua'):
        continue
    t = open(os.path.join(S, fn), encoding='utf-8', errors='replace').read()
    if 'C_Boss01' not in t:
        continue
    for m in re.finditer('C_Boss01', t):
        ln = t[:m.start()].count('\n') + 1
        line = t.split('\n')[ln - 1].strip()
        if fn == 'RoomDataC.lua' and ln < 200:
            continue
        print(f'  {fn}:{ln}  {line[:130]}')

print()
print('=== RoomDataC 里的房间清单 ===')
lines = open(os.path.join(S, 'RoomDataC.lua'), encoding='utf-8', errors='replace').read().split('\n')
for i, l in enumerate(lines):
    m = re.match(r'^\t(\w+)\s*=\s*$', l)
    if m:
        print(f'  {i+1:4d}| {m.group(1)}')

print()
print('=== DSH 日志目录 ===')
for d in (r'C:\Users\HPCT\.dsh\logs', r'C:\Users\HPCT\.dsh\profiles\web'):
    if os.path.isdir(d):
        print(' ', d)
        for f in sorted(os.listdir(d))[-8:]:
            fp = os.path.join(d, f)
            print('    ', f, '<DIR>' if os.path.isdir(fp) else os.path.getsize(fp))
