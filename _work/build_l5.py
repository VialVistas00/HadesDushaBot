# -*- coding: utf-8 -*-
"""
构造评估集 L5 层：解锁 / 获取条件题。

可靠性来源：recipe_lib 里人工整理过的条件链（flat / steps），带源码行号。
这类题正是群里问得最多、也最容易答半截的一类。
"""
import json, os, random, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
OUT = os.path.join(KB, 'eval')
random.seed(7)

lib = json.load(open(os.path.join(KB, 'index', 'recipe_lib.json'), encoding='utf-8'))

WANT_KINDS = ('武器形态', '武器/形态商店', '商店/条件道具',
              '虚空之镜升级', '世界升级', '使魔', '赠礼/信物')

pool = []
for g, items in lib.items():
    for rid, r in items.items():
        if r.get('kind') not in WANT_KINDS:
            continue
        flat = [x for x in (r.get('flat') or []) if x.strip()]
        steps = [s.get('text') for s in (r.get('steps') or []) if s.get('text')]
        body = " ".join(flat) or " ".join(steps)
        if len(body.strip()) < 25:
            continue
        title = (r.get('title') or '').strip()
        if not title or title == rid or title.isascii():
            continue
        pool.append({'game': g, 'id': rid, 'title': title, 'kind': r.get('kind'),
                     'body': body, 'flat': flat, 'steps': steps,
                     'sources': r.get('sources') or []})

print('候选:', len(pool))

# 按 kind 轮转抽，避免某类刷屏
by_kind = {}
for p in pool:
    by_kind.setdefault(p['kind'], []).append(p)
for k in by_kind:
    random.shuffle(by_kind[k])

TARGET = 40
sel = []
while len(sel) < TARGET:
    moved = False
    for k in list(by_kind):
        if by_kind[k] and len(sel) < TARGET:
            sel.append(by_kind[k].pop())
            moved = True
    if not moved:
        break

QT = ['{t}怎么解锁', '{t}怎么获得', '{t}需要什么条件', '{t}怎么才能拿到', '{t}的解锁条件']
# 内部字段名：玩家看不懂，回答里出现就是「没说人话」（persona 里明令禁止）
INTERNAL_FIELDS = ['RequiredTextLines', 'RequiredFalseTextLines', 'RequiredRooms',
                   'RequiredSourceValue', 'RequiredMaxHealthFraction', 'InheritFrom',
                   'GameStateRequirements', 'TextLinesRecord', 'RequiredTrait']

cases = []
for i, r in enumerate(sel, 1):
    q = random.choice(QT).replace('{t}', r['title'])

    # 判分锚：要能在答案里核对的**具体东西**（对话名/道具名/专有名词）
    # 不抽纯数字——「01」这种几乎任何答案都含，等于没判。
    keys = set()
    for m in re.findall(r'「([^」]{2,24})」', r['body']):
        m = m.strip()
        if not re.fullmatch(r'\d+', m):
            keys.add(m)
    for m in re.findall(r'\b[A-Z][A-Za-z0-9_]{5,}\b', r['body']):
        keys.add(m)
    keys = [k for k in keys if len(k) >= 2][:6]

    cases.append({
        'id': 'L5-%03d' % i,
        'layer': 'L5-unlock',
        'difficulty': 'medium' if len(r['flat']) <= 2 else 'hard',
        'game': r['game'],
        'question': q,
        'expected': {
            'must_contain_any': keys,
            'must_not_contain': INTERNAL_FIELDS,
            'answer_note': r['body'][:300],
        },
        'sources': r['sources'][:3],
        'verified': 'partial',
        'verify_method': 'recipe_lib_flat',
    })

p = os.path.join(OUT, 'l5_unlock.json')
json.dump({'count': len(cases), 'cases': cases}, open(p, 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('写出', p, len(cases), '条')

print('\n=== 样本 6 条 ===')
for c in cases[:6]:
    print(f"  {c['id']} [{c['game']}] {c['question']}")
    print(f"        须含其一: {c['expected']['must_contain_any'][:4]}")
    print(f"        参考: {c['expected']['answer_note'][:100]}")
    print(f"        出处: {c['sources'][:1]}")
