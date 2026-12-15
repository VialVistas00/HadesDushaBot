# -*- coding: utf-8 -*-
"""探查：能做评估集的素材有多少、质量如何。"""
import collections, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
lib = json.load(open(os.path.join(KB, 'index', 'recipe_lib.json'), encoding='utf-8'))

kinds = collections.Counter()
has_src = 0
has_answer = 0
src_ok = 0
alias_cnt = []
samples = {}

for g, items in lib.items():
    for rid, r in items.items():
        k = r.get('kind') or '?'
        kinds[k] += 1
        srcs = r.get('sources') or []
        if srcs:
            has_src += 1
            # sources 里有没有带行号
            if any(re.search(r'\d', s) for s in srcs):
                src_ok += 1
        desc = (r.get('description') or '') + ' '.join(r.get('flat') or [])
        if len(desc.strip()) > 30:
            has_answer += 1
        alias_cnt.append(len(r.get('aliases') or []))
        if k not in samples and len(desc.strip()) > 80:
            samples[k] = (g, rid, r)

print('=== recipe_lib 概览 ===')
print('  条目总数:', sum(kinds.values()))
print('  有 sources:', has_src, ' 其中带行号:', src_ok)
print('  有实质内容(>30字):', has_answer)
print('  别名 平均/中位:', round(sum(alias_cnt)/len(alias_cnt), 1), sorted(alias_cnt)[len(alias_cnt)//2])
print('\n  kind 分布:')
for k, v in kinds.most_common():
    print(f'    {k}: {v}')

print('\n=== 每类一个样本（前 90 字）===')
for k, (g, rid, r) in list(samples.items())[:6]:
    d = (r.get('description') or ' '.join(r.get('flat') or [])).strip()
    print(f'\n[{k}] {g}/{rid}  「{r.get("title")}」')
    print('   ', d[:90].replace('\n', ' '))
    print('    sources:', (r.get('sources') or [])[:2])

# 真实提问
act = os.path.join(KB, '..', 'qq-bridge')  # 本地没有，跳过
print('\n=== 真实提问来源 ===')
print('  本地无 C:\\qq-bridge，需从 VM 提取')
