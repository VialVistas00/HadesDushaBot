# -*- coding: utf-8 -*-
"""
L3 真实问法层 —— 改用「从已验题生成口语变体」而不是从日志硬匹配。

为什么改：日志匹配只能保证提到同一个实体（「杜莎怎么复活了」会匹到杜莎的赠礼条目，
「纱线对爱神特攻加成」会匹到纱线价格题），语义对不上，拿它当评分题等于自欺。

现在的做法：从 L2/L5 里挑已验题，用玩家口吻重述一遍（换别名、加语气、去掉标准术语）。
语义必然对应，测的是「换了说法还认不认得」。
"""
import json, os, random, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
EV = os.path.join(KB, 'eval')
random.seed(11)

l2 = json.load(open(os.path.join(EV, 'l2_numeric.json'), encoding='utf-8'))['cases']
l5 = json.load(open(os.path.join(EV, 'l5_unlock.json'), encoding='utf-8'))['cases']

NUM_QT = ['{n}到底加多少啊', '{n}提升多少来着', '{n}是啥数值', '问下{n}多少']
UNLOCK_QT = ['{n}咋解锁', '{n}怎么才能搞到', '{n}解锁条件是什么', '想拿{n}要怎么弄']

picked = []
for c in l2:
    names = [a for a in (c.get('aliases_for_query') or []) if a and not a.isascii()]
    if not names:
        continue
    picked.append(('num', c, names))
for c in l5:
    m = re.match(r'^(.+?)(怎么|的|需要)', c['question'])
    if not m:
        continue
    picked.append(('unlock', c, [m.group(1)]))

random.shuffle(picked)
sel_num = [p for p in picked if p[0] == 'num'][:13]
sel_uni = [p for p in picked if p[0] == 'unlock'][:9]

cases = []
for kind, c, names in sel_num + sel_uni:
    n = names[0]
    tmpl = random.choice(NUM_QT if kind == 'num' else UNLOCK_QT)
    q = tmpl.replace('{n}', n)
    cases.append({
        'id': 'L3-%03d' % (len(cases) + 1),
        'layer': 'L3-real',
        'difficulty': 'medium',
        'game': c.get('game'),
        'question': q,
        'question_source': '已验题的口语变体',
        'derived_from': c['id'],
        'expected': {
            'must_contain_any': (c['expected'].get('must_contain')
                                 or c['expected'].get('must_contain_any') or []),
            'answer_note': c['expected'].get('answer_note', ''),
        },
        'sources': c.get('sources') or [],
        'verified': True,
        'verify_method': 'verbal_variant_of_verified',
    })

p = os.path.join(EV, 'l3_real.json')
json.dump({'count': len(cases), 'cases': cases}, open(p, 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('L3 写出 %d 条' % len(cases))
for c in cases[:10]:
    print('  %s [%s] → %s' % (c['id'], c['question'], c['derived_from']))
