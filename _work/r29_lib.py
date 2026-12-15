# -*- coding: utf-8 -*-
import os, json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

LIB = r'D:\hades-kb\index\recipe_lib.json'
lib = json.load(open(LIB, encoding='utf-8'))
NK = {"武器/形态商店", "虚空之镜升级", "资源", "赏金", "世界升级"}

targets = [
    ('hades1', 'BossDifficultyShrineUpgrade'),
    ('hades1', 'HarpyDifficultyShrineUpgrade'),
    ('hades1', 'NoInvulnerabilityShrineUpgrade'),
    ('hades2', 'StaffClearCastAspect'),
    ('hades2', 'StaffSelfHitAspect'),
    ('hades2', 'MixerGBoss'),
    ('hades2', 'StaffRaiseDeadAspect'),
    ('hades2', 'PlantQFang'),
    ('hades2', 'DaggerBlockAspect'),
    ('hades2', 'OreHGlassrock'),
]

print('=== top-level ===')
for g in lib:
    print(g, len(lib[g]))

print()
print('=== kind census ===')
from collections import Counter
c = Counter()
for g in lib:
    for rid, r in lib[g].items():
        c[(g, r.get('kind'))] += 1
for k, v in sorted(c.items(), key=lambda x: -x[1]):
    print(k, v)

print()
print('=== target entries ===')
for g, rid in targets:
    r = lib.get(g, {}).get(rid)
    print('-' * 70)
    if r is None:
        print('MISSING', g, rid)
        continue
    print(g, rid, '| kind =', r.get('kind'))
    print(json.dumps(r, ensure_ascii=False, indent=2)[:2500])

print()
print('=== total numeric-kind gaps ===')
n = 0
import re
for g in lib:
    for rid, r in lib[g].items():
        if r.get('kind') not in NK:
            continue
        flat = r.get('flat')
        body = " ".join([r.get('description') or "",
                         (" ".join(flat) if isinstance(flat, list) else (str(flat) if flat else "")),
                         " ".join((s.get('text') or '') for s in (r.get('steps') or []) if isinstance(s, dict))])
        if not body.strip() or not re.search(r'\d', body):
            n += 1
print('count =', n)
