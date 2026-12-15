# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H1 = r'D:\hades-kb\raw\hades1\Scripts'
files = [f for f in os.listdir(H1) if f.endswith('.lua')]
PATS = ['HouseCerberus', 'Snack', 'Kibble', 'DogBone', 'Cerberus', 'CerberusBowl', 'Styx']

print('### HouseCerberus *')
for fn in sorted(files):
    fp = os.path.join(H1, fn)
    t = open(fp, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'HouseCerberus\w*', t):
        ln = t[:m.start()].count('\n') + 1
        print(f'  {fn}:{ln}  {t.split(chr(10))[ln-1].strip()[:170]}')

print()
print('### NPCData 6240-6330')
lines = open(os.path.join(H1, 'NPCData.lua'), encoding='utf-8', errors='replace').read().split('\n')
for i in range(6239, 6330):
    print(f'{i+1:5d}| {lines[i]}')
