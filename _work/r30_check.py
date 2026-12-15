# -*- coding: utf-8 -*-
"""抽查 fill_costs 抽取的 3 条是否与源码一致。"""
import os, io, sys, json, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

RAW2 = r'D:\hades-kb\raw\hades2\Scripts'

def show(fn, a, b):
    lines = open(os.path.join(RAW2, fn), encoding='utf-8', errors='replace').read().split('\n')
    print('=' * 70)
    print(f'{fn} [{a}-{b}]')
    for i in range(a - 1, min(len(lines), b)):
        print(f'{i+1:5d}| {lines[i]}')

show('WorldUpgradeData.lua', 153, 172)
print()
show('WeaponShopData.lua', 357, 380)
