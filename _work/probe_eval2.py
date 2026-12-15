# -*- coding: utf-8 -*-
"""确认：recipe_lib 的条目能否在 entries 里找到对应的中文原文（做标准答案用）。"""
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
TAG = re.compile(r'\{[^}]*\}|\$[\w\.]+(?:\[\d+\])?')

# 建 zh-CN 索引： (game, id) -> [(file, text)]
idx = {}
for line in open(os.path.join(KB, 'index', 'entries.jsonl'), encoding='utf-8', errors='replace'):
    d = json.loads(line)
    f = d.get('file') or ''
    if '/zh-CN/' not in f:
        continue
    t = TAG.sub(' ', d.get('text') or '')
    t = re.sub(r'\s{2,}', ' ', t).strip()
    if len(t) < 2:
        continue
    idx.setdefault((d['game'], d['id']), []).append((f, t))
print('zh-CN 可索引概念数:', len(idx))

lib = json.load(open(os.path.join(KB, 'index', 'recipe_lib.json'), encoding='utf-8'))
matched = []
for g, items in lib.items():
    for rid, r in items.items():
        hit = idx.get((g, rid))
        if not hit:
            continue
        f, txt = hit[0]
        # 要 DisplayName 和 Description 都有内容的
        has_name = 'DisplayName:' in txt
        desc = txt.split('Description:', 1)[1].strip() if 'Description:' in txt else ''
        if has_name and 15 <= len(desc) <= 400:
            matched.append({
                'game': g, 'id': rid, 'title': r.get('title'),
                'kind': r.get('kind'), 'file': f, 'text': txt,
                'desc': desc, 'aliases': r.get('aliases') or [],
            })

print('可做评估集的候选（有中文原文+描述）:', len(matched))
print()
for m in matched[:10]:
    print('─' * 60)
    print(f"[{m['kind']}] {m['game']}/{m['id']}  「{m['title']}」")
    print('  原文:', m['text'][:120])
    print('  别名:', m['aliases'][:4])

# 按 kind 分布
import collections
c = collections.Counter(m['kind'] for m in matched)
print('\n候选的 kind 分布:')
for k, v in c.most_common():
    print(f'  {k}: {v}')
