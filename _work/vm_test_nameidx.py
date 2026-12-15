# -*- coding: utf-8 -*-
"""验证名字索引接入后，之前失败的那批能不能挖对。"""
import json, os, sys
sys.path.insert(0, r'D:\hades-kb\tools')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import mine

KB = r'D:\hades-kb'
es = json.load(open(os.path.join(KB, 'eval', 'eval_set.json'), encoding='utf-8'))
base = json.load(open(os.path.join(KB, 'eval', 'baseline.json'), encoding='utf-8'))
cmap = {c['id']: c for c in es['cases']}

bad = [r['id'] for r in base['details']
       if r['layer'] == 'L2-numeric' and not r['mine_hit']][:8]

print('名字索引游戏数:', len(mine._names()))
for cid in bad:
    c = cmap[cid]
    keys = (c['expected'].get('must_contain') or c['expected'].get('must_contain_any') or [])
    print('=' * 68)
    print('%s  %s' % (cid, c['question']))
    print('   期望 %s' % c['expected']['answer_note'])
    nh = mine.name_hits(c['question'], c.get('game'))
    print('   名字命中:', nh[:4])
    r = mine.mine(c['question'], game=c.get('game'), want_save=False)
    txt = '\n'.join(r['conclusion'])
    hit = any(k in txt for k in keys) if keys else None
    print('   mine ok=%s 命中=%s' % (r['ok'], hit))
    for x in r['conclusion'][:2]:
        print('      ·', x[:110])
