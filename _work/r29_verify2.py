# -*- coding: utf-8 -*-
"""合并后复测（第二轮）：多种问法命中 + 无占位符 + 跨游戏不串。"""
import os, sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import importlib
import recipe_lookup as rl
importlib.reload(rl)

CASES = [
    # (问法, 期望 id 或 None=只要命中即可)
    ('极端措施几级', 'BossDifficultyShrineUpgrade'),
    ('极端措施什么效果', 'BossDifficultyShrineUpgrade'),
    ('个人责任', 'NoInvulnerabilityShrineUpgrade'),
    ('禁用无敌帧有什么用', 'NoInvulnerabilityShrineUpgrade'),
    ('哈耳庇厄强化怎么解锁', 'HarpyDifficultyShrineUpgrade'),
    ('敌手之誓', None),                      # 应命中 Hades2 的 sys_boss_difficulty_pact，不能被 Hades1 抢
    ('珍珠哪里刷', 'MixerGBoss'),
    ('尖牙怎么获得', 'PlantQFang'),
    ('曜石哪里挖', 'OreHGlassrock'),
    ('喀耳刻形态要什么材料', 'StaffClearCastAspect'),
    ('摩墨斯形态怎么解锁', 'StaffSelfHitAspect'),
    ('阿努比斯形态要什么材料', 'StaffRaiseDeadAspect'),
    ('阿尔忒弥斯形态', 'DaggerBlockAspect'),
    ('BossDifficultyShrineUpgrade', 'BossDifficultyShrineUpgrade'),
    ('OreHGlassrock', 'OreHGlassrock'),
    ('哈耳庇厄强化', 'HarpyDifficultyShrineUpgrade'),
]

BAD = ('查不到', '暂无数据', '（暂无）', '不知道', '占位', 'TODO', '未收录', '资料库查询员')
ok = 0
fail = []

for q, want in CASES:
    r = rl.lookup(q)
    if not r:
        fail.append((q, 'None', '未命中'))
        print(f'[FAIL] {q}: 未命中')
        continue
    rid = r.get('id')
    text = rl.format_recipe(r)
    bad = [b for b in BAD if b in text]
    status = 'OK'
    if want and rid != want:
        status = f'FAIL(期望 {want})'
    if bad:
        status = f'FAIL(占位词 {bad})'
    if status == 'OK':
        ok += 1
    else:
        fail.append((q, rid, status))
    print(f'[{status}] {q}  ->  {rid} | {r.get("title")}')
    if q == '敌手之誓':
        print(f'        （这条应属于 Hades2：kind={r.get("kind")} game={r.get("game")}）')

print()
print(f'通过 {ok}/{len(CASES)}')
if fail:
    print('失败项：')
    for f in fail:
        print('  ', f)
else:
    print('全部通过')

# 关键条目正文抽样（确认不是占位）
print()
print('=== 抽样渲染（个人责任） ===')
print(rl.format_recipe(rl.lookup('个人责任')))
