# -*- coding: utf-8 -*-
"""抽查 L2：随机取 8 条，回源码核对答案锚是否真的对。"""
import json, os, random, re, sys
sys.path.insert(0, r'D:\数据文件\项目\Hades杜莎bot\hades-kb\tools')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import mine

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
d = json.load(open(os.path.join(KB, 'eval', 'l2_numeric.json'), encoding='utf-8'))
random.seed(99)
sample = random.sample(d['cases'], 8)

for c in sample:
    src = c['sources'][0]                      # 形如 "hades1 Scripts/TraitData.lua:3098"
    m = re.match(r'(hades\d) Scripts/(.+?):(\d+)', src)
    g, fn, line = m.group(1), m.group(2), int(m.group(3))
    p = os.path.join(KB, 'raw', g, 'Scripts', fn)
    print('=' * 66)
    print(f"{c['id']}  {c['question']}")
    print(f"  期望含: {c['expected']['must_contain']}   ({c['expected']['answer_note']})")
    if not os.path.exists(p):
        print('  !! 文件不存在', p)
        continue
    lines = open(p, encoding='utf-8', errors='ignore').read().splitlines()
    lo, hi = max(0, line - 3), min(len(lines), line + 14)
    print(f'  源码 {fn}:{line}')
    for i in range(lo, hi):
        mark = '>>' if i == line - 1 else '  '
        print(f'  {mark}{i+1:6d}| {lines[i][:110]}')
