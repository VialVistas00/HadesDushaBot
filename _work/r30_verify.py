# -*- coding: utf-8 -*-
"""抽查本轮批量补全的条目（世界升级 / 形态 / 资源 / 赏金）。"""
import os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import recipe_lookup as rl

CASES = [
    '月尘怎么获得',
    '铁矿哪里挖',
    '泪珠有什么用',
    '清洁泉水要什么材料',
    '命定干预需要什么材料',
    '潘形态怎么解锁',
    '原初试炼难度',
    '海盐试炼',
]
for q in CASES:
    r = rl.lookup(q)
    print('=' * 70)
    print('Q:', q)
    if not r:
        print('  !! 未命中')
        continue
    print('  ->', r.get('id'), '|', r.get('title'), '| kind =', r.get('kind'))
    out = rl.format_recipe(r)
    print(out[:900])
