# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H1 = r'D:\hades-kb\raw\hades1'
fp = os.path.join(H1, 'Scripts', 'WeaponUpgradeData.lua')
t = open(fp, encoding='utf-8', errors='replace').read()
lines = t.split('\n')
print('total lines', len(lines))

# 找所有 WeaponName / RequiredInvestmentTraitName / TextId 结构
for i, l in enumerate(lines, 1):
    if re.search(r'WeaponName\s*=|RequiredInvestmentTraitName|^\s*WeaponUpgrade\w*\s*=|Icon\s*=\s*"WeaponUpgrade', l):
        print(f'{i:5d}| {l.strip()[:150]}')
