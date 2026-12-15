# -*- coding: utf-8 -*-
"""诊断：L2 失败样本在 mine 里到底发生了什么。"""
import json, os, re, sys
sys.path.insert(0, r'D:\hades-kb\tools')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import mine

KB = r'D:\hades-kb'
es = json.load(open(os.path.join(KB, 'eval', 'eval_set.json'), encoding='utf-8'))
base = json.load(open(os.path.join(KB, 'eval', 'baseline.json'), encoding='utf-8'))
bad_ids = [r['id'] for r in base['details']
           if r['layer'] == 'L2-numeric' and not r['mine_hit']][:6]
cmap = {c['id']: c for c in es['cases']}

for cid in bad_ids:
    c = cmap[cid]
    print('=' * 70)
    print('%s  %s' % (cid, c['question']))
    print('  期望: %s   出处: %s' % (c['expected']['answer_note'], c['sources'][0]))

    cand = mine.candidates(c['question'], c.get('game'))
    wc = mine.weapon_candidates(c['question'])
    print('  候选: %s + %s' % (wc[:3], cand[:6]))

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
    print('  用中文名直接找: %s' % (target,))

    r = mine.mine(c['question'], game=c.get('game'), want_save=False)
    print('  mine 结论 %d 条, ok=%s' % (len(r['conclusion']), r['ok']))
    for x in r['conclusion'][:2]:
        print('     ·', x[:120])
    for e in r['evidence'][:2]:
        print('     [%s] %s' % (e['id'], e['src']))
