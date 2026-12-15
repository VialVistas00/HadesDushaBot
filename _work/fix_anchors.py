# -*- coding: utf-8 -*-
"""修空判分锚 + 用干净口径重算基线。"""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
EV = os.path.join(KB, 'eval')

# ── 1. 找空锚题，标记为不可自动判分 ──────────────────────────
d = json.load(open(os.path.join(EV, 'eval_set.json'), encoding='utf-8'))
emptied = []
for c in d['cases']:
    ex = c.get('expected') or {}
    keys = ex.get('must_contain') or ex.get('must_contain_any') or []
    if c['layer'] != 'L4-trap' and not keys:
        c['auto_scoreable'] = False
        c['note_no_anchor'] = '判分锚为空：条件链里全是内部字段名，过滤后没剩下可核对的实体'
        emptied.append(c['id'])

json.dump(d, open(os.path.join(EV, 'eval_set.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('空判分锚的题:', len(emptied), emptied)

total_auto = sum(1 for c in d['cases'] if c.get('auto_scoreable', True) and c['layer'] != 'L4-trap')
print('可自动判分的题（净）:', total_auto)

# ── 2. 用干净口径重算 ────────────────────────────────────────
b = json.load(open(os.path.join(EV, 'baseline.json'), encoding='utf-8'))
det = b['details']
clean = [r for r in det if r['keys']]

print('\n=== 干净口径（剔除空锚题）===')
print('%-12s %6s %10s %10s' % ('层', '题数', '/answer', 'hades_mine'))
tot = {'n': 0, 'a': 0, 'm': 0}
for lay in ('L2-numeric', 'L3-real', 'L5-unlock'):
    rs = [r for r in clean if r['layer'] == lay]
    if not rs:
        continue
    a = sum(1 for r in rs if r['answer_hit'])
    m = sum(1 for r in rs if r['mine_hit'])
    print('%-12s %6d %9.1f%% %9.1f%%' % (lay, len(rs), a / len(rs) * 100, m / len(rs) * 100))
    tot['n'] += len(rs); tot['a'] += a; tot['m'] += m
print('-' * 40)
print('%-12s %6d %9.1f%% %9.1f%%' % ('合计', tot['n'], tot['a'] / tot['n'] * 100,
                                     tot['m'] / tot['n'] * 100))

# ── 3. L5 退化的具体条目 ─────────────────────────────────────
print('\n=== L5 里 mine 没中的（看是不是真退化）===')
prev = json.load(open(os.path.join(EV, 'baseline_prev.json'), encoding='utf-8')) \
    if os.path.exists(os.path.join(EV, 'baseline_prev.json')) else None
for r in [x for x in clean if x['layer'] == 'L5-unlock' and not x['mine_hit']][:8]:
    print('  %s %s' % (r['id'], r['question'][:40]))
    print('       需含 %s' % (r['keys'][:3] or '（空）'))
