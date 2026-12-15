# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H1 = r'D:\hades-kb\raw\hades1\Scripts'
files = [f for f in os.listdir(H1) if f.endswith('.lua')]

def show(fn, a, b):
    fp = os.path.join(H1, fn)
    lines = open(fp, encoding='utf-8', errors='replace').read().split('\n')
    print('=' * 70)
    print(f'{fn} [{a}-{b}]')
    for i in range(a - 1, min(len(lines), b)):
        print(f'{i+1:5d}| {lines[i]}')

print('### function RandomChance')
for fn in sorted(files):
    fp = os.path.join(H1, fn)
    t = open(fp, encoding='utf-8', errors='replace').read()
    m = re.search(r'function RandomChance', t)
    if m:
        ln = t[:m.start()].count('\n') + 1
        print(f'-> {fn}:{ln}')
        show(fn, ln, ln + 14)

print()
print('### BoonData 基础概率')
for fn in sorted(files):
    fp = os.path.join(H1, fn)
    t = open(fp, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'BoonData\s*=|RareChance\s*=|EpicChance\s*=|LegendaryChance\s*=', t):
        ln = t[:m.start()].count('\n') + 1
        print(f'  {fn}:{ln}  {t.split(chr(10))[ln-1].strip()[:120]}')
