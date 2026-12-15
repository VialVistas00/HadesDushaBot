# -*- coding: utf-8 -*-
import os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H1 = r'D:\hades-kb\raw\hades1\Scripts'

def show(fn, a, b, tag=''):
    fp = os.path.join(H1, fn)
    print('=' * 78)
    print(f'{fn} [{a}-{b}] {tag}')
    lines = open(fp, encoding='utf-8', errors='replace').read().split('\n')
    for i in range(a - 1, min(len(lines), b)):
        print(f'{i+1:5d}| {lines[i]}')

show('UpgradeChoice.lua', 595, 665, 'GetUpgradedRarity')
print()
show('TraitData.lua', 20075, 20135, 'Temporary / SuperTemporary BoonRarity')
print()
show('TraitScripts.lua', 2370, 2420, 'AddSuperRarityBoost')
print()
show('Interactables.lua', 635, 675, 'Ariadne yarn trigger')
