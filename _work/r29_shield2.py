# -*- coding: utf-8 -*-
"""核对盾形态真实顺序：找 WeyponUpgrade 顺序表与各 Aspect 的 Definition。"""
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H1 = r'D:\hades-kb\raw\hades1'
S = os.path.join(H1, 'Scripts')
KEYS = ['ShieldRushBonusProjectileTrait', 'ShieldTwoShieldTrait',
        'ShieldBaseUpgradeTrait', 'ShieldLoadAmmoTrait', 'UpgradeOrder', 'AspectOrder']

hits = {k: [] for k in KEYS}
for fn in sorted(os.listdir(S)):
    if not fn.endswith('.lua'):
        continue
    fp = os.path.join(S, fn)
    t = open(fp, encoding='utf-8', errors='replace').read()
    for k in KEYS:
        for m in re.finditer(re.escape(k), t):
            ln = t[:m.start()].count('\n') + 1
            line = t.split('\n')[ln - 1].strip()
            hits[k].append((fn, ln, line))

for k in KEYS:
    print(f'\n### {k} ({len(hits[k])} hits)')
    seen = set()
    for fn, ln, line in hits[k][:25]:
        if (fn, ln) in seen:
            continue
        seen.add((fn, ln))
        print(f'  {fn}:{ln}  {line[:160]}')
