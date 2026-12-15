# -*- coding: utf-8 -*-
"""验证本轮新增的 3 条重复推脱答案。"""
import os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import recipe_lookup as rl

CASES = [
    ('阿里阿德涅的纱线提升多少', 'TemporaryBoonRarityTrait'),
    ('纱线有什么用', 'TemporaryBoonRarityTrait'),
    ('第四层狗粮',
     'CerberusKey'),
    ('狗粮出现规律', 'CerberusKey'),
    ('欧律狄刻未来祝福提升几次', 'SuperTemporaryBoonRarityTrait'),
    ('AddSuperRarityBoost', 'SuperTemporaryBoonRarityTrait'),
]
ok = 0
for q, want in CASES:
    r = rl.lookup(q)
    if not r:
        print(f'[FAIL] {q}: 未命中')
        continue
    good = (r.get('id') == want)
    ok += good
    print(f'[{"OK" if good else "MISS"}] {q} -> {r.get("id")} | {r.get("title")}')
    if not good:
        print('        期望:', want)

print(f'\n通过 {ok}/{len(CASES)}')
for q in ('阿里阿德涅的纱线提升多少', '第四层狗粮'):
    print('\n' + '=' * 70)
    print(rl.format_recipe(rl.lookup(q)))
