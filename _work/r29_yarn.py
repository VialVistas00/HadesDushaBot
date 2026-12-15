# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H1 = r'D:\hades-kb\raw\hades1\Scripts'
KEYS = ['TemporaryBoonRarityTrait', 'AddSuperRarityBoost', 'GetUpgradedRarity',
        'SuperRarity', 'RarityLevels', 'ClearedCerberus', 'CerberusTreat']

files = [f for f in os.listdir(H1) if f.endswith('.lua')]
print('lua files:', len(files))

def grep(pat, limit=40):
    print('\n' + '#' * 70)
    print('###', pat)
    n = 0
    for fn in sorted(files):
        fp = os.path.join(H1, fn)
        t = open(fp, encoding='utf-8', errors='replace').read()
        for m in re.finditer(pat, t):
            ln = t[:m.start()].count('\n') + 1
            line = t.split('\n')[ln - 1].strip()
            print(f'  {fn}:{ln}  {line[:170]}')
            n += 1
            if n >= limit:
                print('  ... (truncated)')
                return

for k in ('TemporaryBoonRarityTrait', 'AddSuperRarityBoost', 'GetUpgradedRarity'):
    grep(re.escape(k))

print('\n=== 文件是否存在 ===')
for f in ('TraitScripts.lua', 'Interactables.lua', 'LootData.lua', 'TraitData.lua'):
    p = os.path.join(H1, f)
    print(' ', f, os.path.isfile(p), os.path.getsize(p) if os.path.isfile(p) else '')
