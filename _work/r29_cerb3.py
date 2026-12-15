# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H1 = r'D:\hades-kb\raw\hades1'
S = os.path.join(H1, 'Scripts')
files = [f for f in os.listdir(S) if f.endswith('.lua')]

print('### Fetid / Sack / Reprieve')
for fn in sorted(files):
    fp = os.path.join(S, fn)
    t = open(fp, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'Fetid\w*|D_Reprieve\w*|Sack\w*', t):
        ln = t[:m.start()].count('\n') + 1
        print(f'  {fn}:{ln}  {t.split(chr(10))[ln-1].strip()[:160]}')

print()
print('### zh-CN: Yarn / TemporaryBoonRarityTrait 显示名')
Z = os.path.join(H1, 'Game', 'Text', 'zh-CN')
for fn in sorted(os.listdir(Z)):
    if not fn.endswith('.sjson'):
        continue
    t = open(os.path.join(Z, fn), encoding='utf-8', errors='replace').read()
    for key in ('Yarn', 'TemporaryBoonRarityTrait', 'SuperTemporaryBoonRarityTrait'):
        for m in list(re.finditer(re.escape(key), t))[:2]:
            s = m.start()
            ln = t[:s].count('\n') + 1
            bs = t.rfind('\n    {', 0, s)
            print(f'--- {fn}:{ln} [{key}]')
            print((t[bs:bs+330] if bs > 0 else t[s:s+330]))
