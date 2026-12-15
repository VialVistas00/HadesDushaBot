# -*- coding: utf-8 -*-
"""分析基线失败原因：是「没找到条目」还是「找到了但没抽对字段」。"""
import json, os, re, sys
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

p = r'D:\数据文件\项目\Hades杜莎bot\hades-kb\eval\baseline.json'
d = json.load(open(p, encoding='utf-8'))
det = d['details']

stat = Counter()
for r in det:
    stat[(r['layer'], bool(r['answer_hit']), bool(r['mine_hit']))] += 1

print('=== 命中矩阵 ===')
print('%-12s %10s %10s %10s' % ('层', '都中', '只mine', '都没中'))
for lay in ('L2-numeric', 'L3-real', 'L5-unlock'):
    both = stat[(lay, True, True)]
    only_m = stat[(lay, False, True)]
    neither = stat[(lay, False, False)]
    only_a = stat[(lay, True, False)]
    print('%-12s %10d %10d %10d  (只answer %d)' % (lay, both, only_m, neither, only_a))

# 看都没中的 L2，判断是不是「字段抽错」
qmap = {}
ev = r'D:\数据文件\项目\Hades杜莎bot\hades-kb\eval\eval_set.json'
es = json.load(open(ev, encoding='utf-8'))
for c in es['cases']:
    qmap[c['id']] = c

print('\n=== 都没中的 L2（前 10）：期望字段 vs 问题问法 ===')
n = 0
field_stats = Counter()
for r in det:
    if r['layer'] != 'L2-numeric' or r['answer_hit'] or r['mine_hit']:
        continue
    c = qmap.get(r['id'])
    if not c:
        continue
    note = c['expected'].get('answer_note', '')
    m = re.match(r'(\w+)\s*=', note)
    fld = m.group(1) if m else '?'
    field_stats[fld] += 1
    if n < 10:
        print('  %s %-30s 期望 %s' % (r['id'], r['question'][:28], note[:40]))
        n += 1

print('\n=== 失败题的字段分布 ===')
for k, v in field_stats.most_common():
    print('  %-14s %d' % (k, v))

# 问题类型 vs 字段是否匹配
print('\n=== 问法关键词 与 期望字段 的错配 ===')
KEYMAP = {
    '多少冥币': 'Cost', '买要多少钱': 'Cost', '价格': 'Cost',
    '持续多久': 'Duration', '冷却': 'Cooldown', '蓄力': 'ChargeTime',
    '伤害': 'Damage', '多少血': 'MaxHealth',
}
miss = 0
for r in det:
    if r['layer'] != 'L2-numeric':
        continue
    c = qmap.get(r['id'])
    if not c:
        continue
    note = c['expected'].get('answer_note', '')
    m = re.match(r'(\w+)\s*=', note)
    fld = m.group(1) if m else '?'
    for kw, expect in KEYMAP.items():
        if kw in c['question'] and fld not in (expect, 'BaseValue', 'BaseDamage'):
            miss += 1
            if miss <= 6:
                print('  %s 「%s」期望 %s，但问法是「%s」' % (r['id'], fld, expect, c['question']))
            break
print('错配合计:', miss)
