# -*- coding: utf-8 -*-
"""
修 L5 的自相矛盾 + 构造 L3（真实问法层）。

L3 的思路：不从零配答案（不可靠），而是拿群里的**真实问法**去匹配已经验证过的
L2/L5 题。同一个知识，用玩家原话再考一遍 —— 这测的是「换了说法还认不认得」。
"""
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
EV = os.path.join(KB, 'eval')
WORK = r'D:\数据文件\项目\Hades杜莎bot\_work'

INTERNAL_FIELDS = ['RequiredTextLines', 'RequiredFalseTextLines', 'RequiredRooms',
                   'RequiredSourceValue', 'RequiredMaxHealthFraction', 'InheritFrom',
                   'GameStateRequirements', 'TextLinesRecord', 'RequiredTrait']

# ── 1. 修 L5：把内部字段名从必含项里剔掉 ────────────────────────
p5 = os.path.join(EV, 'l5_unlock.json')
d5 = json.load(open(p5, encoding='utf-8'))
fixed = 0
for c in d5['cases']:
    ex = c['expected']
    keys = ex.get('must_contain_any') or []
    keep = [k for k in keys if not any(f in k for f in INTERNAL_FIELDS)]
    if len(keep) != len(keys):
        fixed += 1
    ex['must_contain_any'] = keep
json.dump(d5, open(p5, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('L5 修掉 %d 条自相矛盾' % fixed)

# ── 2. 收集已验题的知识锚 ───────────────────────────────────────
anchors = []
for fn, layer in (('l2_numeric.json', 'L2'), ('l5_unlock.json', 'L5')):
    d = json.load(open(os.path.join(EV, fn), encoding='utf-8'))
    for c in d['cases']:
        ex = c['expected']
        keys = (ex.get('must_contain') or ex.get('must_contain_any') or [])
        names = [a for a in (c.get('aliases_for_query') or []) if a and not a.isascii()]
        title = ''
        m = re.search(r'^(.+?)(怎么|的|需要)', c['question'])
        if m:
            title = m.group(1)
        anchors.append({'layer': layer, 'id': c['id'], 'question': c['question'],
                        'game': c.get('game'),
                        'keys': keys, 'names': names + ([title] if title else []),
                        'sources': c.get('sources') or []})

# ── 3. 真实提问 ─────────────────────────────────────────────────
reals = json.load(open(os.path.join(WORK, 'real_qs.json'), encoding='utf-8'))
print('真实提问: %d' % len(reals))

GAME_HINT = ('哈迪斯', '祝福', '形态', '伴偶', '武器', '解锁', '伤害', '稀有',
             '狗粮', '钱袋', '密酒', '仙酒', '双重', '特攻', '塔罗', '火炬', '纱线',
             '稀有度', '爱神', '老爹', '墨纪拉', '倪克斯', '杜莎', '卡戎', '美狄亚')
game_qs = [q for q in reals if any(h in q for h in GAME_HINT)]
print('其中判定为游戏问题: %d' % len(game_qs))


def overlap(a, b):
    def bg(s):
        s = re.sub(r'[^\u4e00-\u9fffA-Za-z0-9]', '', s)
        return {s[i:i + 2] for i in range(len(s) - 1)}
    A, B = bg(a), bg(b)
    if not A or not B:
        return 0.0
    return len(A & B) / min(len(A), len(B))


l3 = []
for q in game_qs:
    best, score = None, 0.0
    for a in anchors:
        # 硬门槛：问题里必须真的出现这个条目的中文名/别名，否则再像也不算。
        # 早先只按二元组比例排序，「杜莎怎么复活了」会以 1.00 匹到某个形态解锁题上。
        hit = any((n and n in q) for n in a['names'])
        if not hit:
            continue
        s = max([overlap(q, n) for n in a['names'] if n in q] or [0])
        if s > score:
            best, score = a, s
    if best and score >= 0.35:
        l3.append({
            'id': 'L3-%03d' % (len(l3) + 1),
            'layer': 'L3-real',
            'difficulty': 'medium',
            'game': best.get('game') or 'hades1',
            'question': q,
            'question_source': '群聊真实提问',
            'derived_from': best['id'],
            'expected': {
                'must_contain_any': best['keys'],
                'answer_note': '同 %s：%s' % (best['id'], best['question']),
            },
            'sources': best['sources'],
            'verified': True,
            'verify_method': 'matched_to_verified',
            'match_score': round(score, 2),
        })

seen, uni = set(), []
for c in l3:
    if c['question'] in seen:
        continue
    seen.add(c['question'])
    uni.append(c)

p3 = os.path.join(EV, 'l3_real.json')
json.dump({'count': len(uni), 'cases': uni}, open(p3, 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('L3 写出 %d 条' % len(uni))
for c in uni[:12]:
    print('  %s [%s] → %s (%.2f)' % (c['id'], c['question'][:32], c['derived_from'], c['match_score']))
