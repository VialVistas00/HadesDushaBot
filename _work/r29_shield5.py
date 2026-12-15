# -*- coding: utf-8 -*-
"""在 zh-CN 文本中查盾形态的官方中文名。"""
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

Z = r'D:\hades-kb\raw\hades1\Game\Text\zh-CN'
KEYS = ['ShieldRushBonusProjectileTrait', 'ShieldTwoShieldTrait',
        'ShieldLoadAmmoTrait', 'ShieldBaseUpgradeTrait', 'Aspect of Chaos',
        'Aspect of Zeus', 'Aspect of Beowulf', 'Aspect of Zagreus']

for fn in sorted(os.listdir(Z)):
    if not fn.endswith('.sjson'):
        continue
    fp = os.path.join(Z, fn)
    t = open(fp, encoding='utf-8', errors='replace').read()
    for k in KEYS:
        if k not in t:
            continue
        for m in list(re.finditer(re.escape(k), t))[:3]:
            s = m.start()
            ln = t[:s].count('\n') + 1
            bs = t.rfind('\n    {', 0, s)
            seg = t[bs:bs + 400] if bs > 0 else t[s:s + 400]
            print(f'--- {fn}:{ln} [{k}]')
            print(seg)
            print()
