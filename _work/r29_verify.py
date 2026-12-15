# -*- coding: utf-8 -*-
"""合并后实测：多种问法是否命中正确中文条目（不出现占位符）。"""
import os, sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')

import recipe_lookup as rl

QUERIES = [
    # 正式名
    '极端措施几级',
    '个人责任是什么效果',
    '哈耳庇厄强化怎么解锁',
    # 俗称 / 别名
    '敌手之誓',
    '禁用无敌帧有什么用',
    # 材料 / 资源名
    '珍珠哪里刷',
    '尖牙怎么获得',
    '曜石哪里挖',
    # 形态
    '喀耳刻形态要什么材料',
    '摩墨斯形态怎么解锁',
    '阿努比斯形态要什么材料',
    '阿尔忒弥斯形态',
    # ID
    'BossDifficultyShrineUpgrade',
    'OreHGlassrock',
]

BAD = ('查不到', '暂无', '不知道', '占位', 'TODO', '（暂无数据）', '未收录')

for q in QUERIES:
    try:
        r = rl.lookup(q)
    except Exception as e:
        print(f'\n### {q}\n  !! lookup 异常: {type(e).__name__}: {e}')
        continue
    print('\n' + '=' * 78)
    print('Q:', q)
    if not r:
        print('  -> 未命中（None）')
        continue
    rid = r.get('id')
    ttl = r.get('title')
    desc = (r.get('description') or '')
    print(f'  -> id={rid} | title={ttl} | kind={r.get("kind")}')
    print(f'  desc: {desc[:120]}')
    hit_bad = [b for b in BAD if b in (desc or '') or b in (ttl or '')]
    if hit_bad:
        print('  !! 含占位词:', hit_bad)
    print('  --- 渲染 ---')
    print(rl.format_recipe(r))
