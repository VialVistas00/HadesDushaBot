# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def show(path, a, b, tag=''):
    print('=' * 78)
    print('FILE:', os.path.basename(path), f'[{a}-{b}]', tag)
    lines = open(path, encoding='utf-8', errors='replace').read().split('\n')
    for i in range(max(0, a - 1), min(len(lines), b)):
        print(f'{i+1:5d}| {lines[i]}')

H1 = r'D:\hades-kb\raw\hades1\Scripts'
show(os.path.join(H1, 'MetaUpgradeData.lua'), 915, 980, 'HardMode list')
print()
M = os.path.join(H1, 'MetaUpgrades.lua')
t = open(M, encoding='utf-8', errors='replace').read()
lines = t.split('\n')

print('=== MetaUpgrades.lua: CostTable / ResourceName / Darkness refs ===')
for i, line in enumerate(lines, 1):
    if re.search(r'CostTable|ResourceName|MetaPoint|Darkness|TryPurchase|SpendResource', line):
        print(f'{i:5d}| {line.strip()[:170]}')
