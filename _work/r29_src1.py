# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def show(path, a, b, tag=''):
    print('=' * 78)
    print('FILE:', path, f'[{a}-{b}]', tag)
    if not os.path.isfile(path):
        print('  !! NOT FOUND')
        return
    lines = open(path, encoding='utf-8', errors='replace').read().split('\n')
    for i in range(max(0, a - 1), min(len(lines), b)):
        print(f'{i+1:5d}| {lines[i]}')

H1 = r'D:\hades-kb\raw\hades1\Scripts'
H2 = r'D:\hades-kb\raw\hades2\Scripts'

show(os.path.join(H1, 'MetaUpgradeData.lua'), 770, 890, 'shrine upgrades')
