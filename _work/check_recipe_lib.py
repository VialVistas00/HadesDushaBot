# -*- coding: utf-8 -*-
import collections, json, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

P = r'D:\数据文件\项目\Hades杜莎bot\hades-kb\index\recipe_lib.json'
lib = json.load(open(P, encoding='utf-8'))

kinds = collections.Counter()
fields = collections.Counter()
samples = {}
for g, items in lib.items():
    for rid, r in items.items():
        k = r.get('kind')
        kinds[k] += 1
        for f in r:
            fields[f] += 1
        if k not in samples:
            samples[k] = (g, rid, r)

print('kind 分布:')
for k, n in kinds.most_common():
    print(f'  {k}: {n}')
print('\n字段出现次数:')
for f, n in fields.most_common():
    print(f'  {f}: {n}')

print('\n"数值数据" 样本:')
if '数值数据' in samples:
    g, rid, r = samples['数值数据']
    print(f'  {g} / {rid}')
    print(' ', json.dumps(r, ensure_ascii=False)[:400])
else:
    print('  (没有这个 kind)')
