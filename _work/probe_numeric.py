# -*- coding: utf-8 -*-
"""探查：从源码能抽出多少「trait + 明确数值」对，作为评估集主力。"""
import collections, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
RAW = os.path.join(KB, 'raw')

# 只关心能给出**确定数字**的字段（排除 Multiplier=0 这种占位）
NUM_FIELDS = ('BaseValue', 'BaseDamage', 'Damage', 'RarityBonus', 'Cost',
              'Cooldown', 'ChargeTime', 'Duration', 'MaxHealth', 'Health')

# zh-CN 中文名反查
names = {}
for line in open(os.path.join(KB, 'index', 'entries.jsonl'), encoding='utf-8', errors='replace'):
    d = json.loads(line)
    if '/zh-CN/' not in (d.get('file') or ''):
        continue
    t = (d.get('text') or '')
    m = re.search(r'DisplayName:\s*([^|\\\n]+)', t)
    if not m:
        continue
    nm = m.group(1).replace('{', '').replace('}', '').strip()
    if 1 < len(nm) < 24:
        names.setdefault((d['game'], d['id']), nm)

print('有中文名的概念:', len(names))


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


rows = []
for g in ('hades1', 'hades2'):
    d = os.path.join(RAW, g, 'Scripts')
    if not os.path.isdir(d):
        continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.lua') or 'Trait' not in fn:
            continue
        text = open(os.path.join(d, fn), encoding='utf-8', errors='ignore').read()
        # 顶层 trait 定义
        for m in re.finditer(r"^\t([A-Z][A-Za-z0-9_]+)\s*=\s*$", text, re.M):
            ident = m.group(1)
            blk, line = block_of(text, ident)
            if not blk or len(blk) < 60:
                continue
            cn = names.get((g, ident))
            if not cn:
                continue
            got = {}
            for fld in NUM_FIELDS:
                mm = re.search(r"\b" + fld + r"\s*=\s*(-?\d+\.?\d*)", blk)
                if mm:
                    v = mm.group(1)
                    if v not in ('0', '0.0', '1', '1.0', '1.00'):   # 跳过多见的占位值
                        got[fld] = v
            if got:
                rows.append({'game': g, 'id': ident, 'cn': cn, 'file': fn,
                             'line': line, 'fields': got})

print('可抽出数值的 trait 数:', len(rows))
c = collections.Counter(f for r in rows for f in r['fields'])
print('\n字段分布:')
for k, v in c.most_common():
    print(f'  {k}: {v}')

print('\n=== 样本 ===')
for r in rows[:12]:
    print(f"  [{r['game']}] {r['cn']}（{r['id']}） {r['file']}:{r['line']}")
    print('      ', r['fields'])
