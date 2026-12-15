# -*- coding: utf-8 -*-
"""列出当前所有「库内条目缺数值」条目，按 kind 分组，供批量补齐。"""
import os, io, sys, json, re
from collections import Counter, defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

LIB = r'D:\hades-kb\index\recipe_lib.json'
NK = {"武器/形态商店", "虚空之镜升级", "资源", "赏金", "世界升级"}

lib = json.loads(open(LIB, encoding='utf-8').read())
buckets = defaultdict(list)

for g in lib:
    for rid, r in lib[g].items():
        if r.get('kind') not in NK:
            continue
        flat = r.get('flat')
        body = " ".join([
            r.get('description') or "",
            (" ".join(str(x) for x in flat) if isinstance(flat, list) else (str(flat) if flat else "")),
            " ".join((s.get('text') or '') for s in (r.get('steps') or []) if isinstance(s, dict)),
        ])
        if not body.strip() or not re.search(r'\d', body):
            buckets[(g, r.get('kind'))].append((rid, r.get('title')))

total = sum(len(v) for v in buckets.values())
print('总缺口:', total)
print()
for (g, k), v in sorted(buckets.items(), key=lambda x: -len(x[1])):
    print(f'### {g} / {k}  —  {len(v)} 条')
    for rid, ttl in v[:40]:
        print(f'   {rid:<32} {ttl}')
    if len(v) > 40:
        print(f'   … 另有 {len(v)-40} 条')
    print()
