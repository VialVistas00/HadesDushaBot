# -*- coding: utf-8 -*-
import sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

p = r'C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml'
lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
print('总行数:', len(lines))

start = None
for i, l in enumerate(lines):
    if 'hades-qa preset BEGIN' in l:
        start = i
        break
print('hades-qa 段起始行:', start + 1 if start is not None else 'NOT FOUND')

if start is not None:
    for i in range(start, min(start + 45, len(lines))):
        print(f'{i+1:4d}: {lines[i][:200]}')
