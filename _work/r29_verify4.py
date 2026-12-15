# -*- coding: utf-8 -*-
"""合并后终验：本轮 10 条库缺 + 3 条重复推脱 + 盾编号质疑。"""
import os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import recipe_lookup as rl

CASES = [
    # 重复推脱 1：纱线
    ('纱线提升多少', 'sys_yarn_rarity_boost'),
    ('阿里阿德涅的纱线有什么用', 'sys_yarn_rarity_boost'),
    ('TemporaryBoonRarityTrait', 'sys_yarn_rarity_boost'),
    # 重复推脱 2：欧律狄刻
    ('欧律狄刻未来祝福', 'SuperTemporaryBoonRarityTrait'),
    ('AddSuperRarityBoost', 'SuperTemporaryBoonRarityTrait'),
    # 重复推脱 3：狗粮
    ('第四层狗粮', 'h1_cerberus_treat'),
    ('狗粮出现规律', 'h1_cerberus_treat'),
    ('萨提尔袋', 'h1_cerberus_treat'),
    # 质疑：盾编号
    ('盾2', 'aspect_shield2'),
    ('盾3', 'aspect_shield3'),
    # 本轮库缺 10 条抽验
    ('极端措施几级', 'BossDifficultyShrineUpgrade'),
    ('个人责任', 'NoInvulnerabilityShrineUpgrade'),
    ('哈耳庇厄强化', 'HarpyDifficultyShrineUpgrade'),
    ('喀耳刻形态要什么材料', 'StaffClearCastAspect'),
    ('摩墨斯形态', 'StaffSelfHitAspect'),
    ('阿努比斯形态', 'StaffRaiseDeadAspect'),
    ('阿尔忒弥斯形态', 'DaggerBlockAspect'),
    ('珍珠哪里刷', 'MixerGBoss'),
    ('尖牙怎么获得', 'PlantQFang'),
    ('曜石哪里挖', 'OreHGlassrock'),
]

ok = 0
bad = []
for q, want in CASES:
    r = rl.lookup(q)
    rid = r.get('id') if r else None
    good = (rid == want)
    ok += good
    if not good:
        bad.append((q, rid, want))
    print(f'[{"OK " if good else "BAD"}] {q:<26} -> {rid}')

print(f'\n通过 {ok}/{len(CASES)}')
for b in bad:
    print('  失败:', b)

print('\n=== 抽样：纱线 ===')
print(rl.format_recipe(rl.lookup('纱线提升多少'))[:1400])
print('\n=== 抽样：狗粮 ===')
print(rl.format_recipe(rl.lookup('第四层狗粮'))[:1400])
