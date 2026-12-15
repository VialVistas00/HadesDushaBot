# -*- coding: utf-8 -*-
"""
构造评估集 L2 层：源码数值题。

可靠性来源：答案直接取自 Lua 字段，问题用游戏内中文名，出处带行号。
评分靠 must_contain（数字的各种写法），可自动判分。
"""
import collections, json, os, random, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
RAW = os.path.join(KB, 'raw')
OUT = os.path.join(KB, 'eval')
os.makedirs(OUT, exist_ok=True)
random.seed(42)

NUM_FIELDS = ('BaseValue', 'BaseDamage', 'Damage', 'RarityBonus', 'Cost',
              'Cooldown', 'ChargeTime', 'Duration', 'MaxHealth', 'Health')

# ── 中文名反查 ────────────────────────────────────────────────────
names = {}
for line in open(os.path.join(KB, 'index', 'entries.jsonl'), encoding='utf-8', errors='replace'):
    d = json.loads(line)
    if '/zh-CN/' not in (d.get('file') or ''):
        continue
    m = re.search(r'DisplayName:\s*([^|\\\n]+)', d.get('text') or '')
    if not m:
        continue
    nm = m.group(1).replace('{', '').replace('}', '').strip()
    if 1 < len(nm) < 24 and not nm.isascii():
        names.setdefault((d['game'], d['id']), nm)


def block_of(text, ident):
    m = re.search(r"^\s*" + re.escape(ident) + r"\s*=\s*$", text, re.M)
    if not m:
        m = re.search(r"^\s*" + re.escape(ident) + r"\s*=\s*\{", text, re.M)
    if not m:
        return None, None
    start = m.start()
    b = text.find("{", m.end() - 1)
    if b < 0:
        return None, None
    depth, i = 0, b
    while i < len(text):
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start:i + 1], text[:start].count("\n") + 1
        i += 1
    return None, None


def exact_line(text, ident):
    """精确定位 ident 定义所在行号。

    原来用 text[:start].count("\\n")+1，遇到文件开头有 BOM/空行会偏 1 行，
    核对出处时会指到上一行的空行上。
    """
    for i, l in enumerate(text.split("\n"), 1):
        if re.match(r"^\s*" + re.escape(ident) + r"\s*=\s*(\{|$)", l):
            return i
    return None


rows = []
for g in ('hades1', 'hades2'):
    d = os.path.join(RAW, g, 'Scripts')
    if not os.path.isdir(d):
        continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.lua') or 'Trait' not in fn:
            continue
        text = open(os.path.join(d, fn), encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r"^\t([A-Z][A-Za-z0-9_]+)\s*=\s*$", text, re.M):
            ident = m.group(1)
            cn = names.get((g, ident))
            if not cn:
                continue
            blk, _ = block_of(text, ident)
            if not blk or len(blk) < 60:
                continue
            line = exact_line(text, ident)
            if not line:
                continue
            got = {}
            for fld in NUM_FIELDS:
                mm = re.search(r"\b" + fld + r"\s*=\s*(-?\d+\.?\d*)", blk)
                if mm and mm.group(1) not in ('0', '0.0', '1', '1.0', '1.00'):
                    got[fld] = mm.group(1)
            if got:
                rows.append({'game': g, 'id': ident, 'cn': cn, 'file': fn,
                             'line': line, 'fields': got})

print('候选 trait:', len(rows))

# ── 按字段组合分层轮转抽取，避免 400 条全是 BaseValue ──────────────
by_set = collections.defaultdict(list)
for r in rows:
    by_set[tuple(sorted(r['fields']))].append(r)
for k in by_set:
    random.shuffle(by_set[k])

TARGET = 100
selected = []
while len(selected) < TARGET:
    moved = False
    for k in list(by_set):
        if by_set[k] and len(selected) < TARGET:
            selected.append(by_set[k].pop())
            moved = True
    if not moved:
        break
print('抽取:', len(selected), ' 字段组合数:', len(by_set))

QT = {
    'BaseValue': ['{cn}提升多少', '{cn}的加成是多少', '{cn}效果有多强', '{cn}加多少'],
    'BaseDamage': ['{cn}基础伤害多少', '{cn}伤害是多少'],
    'Damage': ['{cn}造成多少伤害', '{cn}的伤害数值'],
    'RarityBonus': ['{cn}提升多少稀有度', '{cn}的稀有度加成'],
    'Cost': ['{cn}要多少冥币', '{cn}的价格是多少', '{cn}买要多少钱'],
    'Cooldown': ['{cn}冷却多久', '{cn}的冷却时间'],
    'ChargeTime': ['{cn}蓄力要多久', '{cn}蓄力时间'],
    'Duration': ['{cn}持续多久', '{cn}的持续时间'],
    'MaxHealth': ['{cn}有多少血', '{cn}生命值多少'],
    'Health': ['{cn}有多少血'],
}


def variants(v):
    """数字的合理写法（评分用）。

    只收**原始数值的字面变体**，不做语义换算。
    早先版本把 1.5 同时展开成 150% 和 50%，还是把 Cost=70 算成 6900% ——
    那样答案里出现「50%」就算对，尺子本身就是歪的。
    模型的百分比表述由人工抽检，不参与自动判分。
    """
    out = {v}
    try:
        f = float(v)
    except ValueError:
        return [x for x in out if x]
    if f == int(f):
        out.add(str(int(f)))
        out.add('%.1f' % f)
    out.add(('%.2f' % f).rstrip('0').rstrip('.') or '0')
    return [x for x in out if x]


cases = []
for i, r in enumerate(selected, 1):
    fld = next(iter(r['fields']))
    val = r['fields'][fld]
    tmpl = random.choice(QT.get(fld, ['{cn}的{fld}是多少']))
    q = tmpl.replace('{cn}', r['cn']).replace('{fld}', fld)
    must = variants(val)
    cases.append({
        'id': 'L2-%03d' % i,
        'layer': 'L2-numeric',
        'difficulty': 'easy' if len(r['fields']) == 1 else 'medium',
        'game': r['game'],
        'question': q,
        'aliases_for_query': [r['cn'], r['id']],
        'expected': {
            'must_contain': must,
            'answer_note': '%s = %s' % (fld, val),
            'key_fact': '%s=%s' % (fld, val),
        },
        'sources': ['%s Scripts/%s:%d' % (r['game'], r['file'], r['line'])],
        'verified': True,
        'verify_method': 'lua_field',
    })

p = os.path.join(OUT, 'l2_numeric.json')
json.dump({'count': len(cases), 'cases': cases}, open(p, 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('写出', p, len(cases), '条')

print('\n=== 样本 8 条 ===')
for c in cases[:8]:
    print(f"  {c['id']} [{c['game']}] {c['question']}")
    print(f"        答案须含 {c['expected']['must_contain'][:3]}  | {c['sources'][0]}")
