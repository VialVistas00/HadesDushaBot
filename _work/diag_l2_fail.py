# -*- coding: utf-8 -*-
"""诊断：L2 失败样本在 mine 里到底发生了什么。"""
import json, os, re, sys
sys.path.insert(0, r'D:\数据文件\项目\Hades杜莎bot\hades-kb\tools')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import mine

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
es = json.load(open(os.path.join(KB, 'eval', 'eval_set.json'), encoding='utf-8'))
base = json.load(open(os.path.join(KB, 'eval', 'baseline.json'), encoding='utf-8'))
bad_ids = [r['id'] for r in base['details']
           if r['layer'] == 'L2-numeric' and not r['mine_hit']][:6]
cmap = {c['id']: c for c in es['cases']}

for cid in bad_ids:
    c = cmap[cid]
    print('=' * 70)
    print(f"{cid}  {c['question']}")
    print(f"  期望: {c['expected']['answer_note']}   出处: {c['sources'][0]}")

    # 1. 候选生成了什么
    cand = mine.candidates(c['question'], c.get('game'))
    wc = mine.weapon_candidates(c['question'])
    print(f"  候选: {wc[:3]} + {cand[:6]}")

    # 2. 中文名能否反查到 trait？
    names = c.get('aliases_for_query') or []
    target = None
    for g in ('hades1', 'hades2'):
        for n in names:
            hits = mine.find_ident(n, g)
            if hits:
                target = (g, n, hits[0][0], hits[0][1])
                break
        if target:
            break
    print(f"  用中文名直接找: {target}")

    # 3. mine 实际跑了什么
    r = mine.mine(c['question'], game=c.get('game'), want_save=False)
    print(f"  mine 结论 {len(r['conclusion'])} 条, ok={r['ok']}")
    for x in r['conclusion'][:2]:
        print('     ·', x[:120])
    for e in r['evidence'][:2]:
        print('     [%s] %s' % (e['id'], e['src']))
