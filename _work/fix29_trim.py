# -*- coding: utf-8 -*-
"""gap29_dup_answers.json 收敛为只保留 SuperTemporaryBoonRarityTrait（另两条已并入旧条目）。"""
import json, os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

p = r'D:\数据文件\项目\Hades杜莎bot\_work\gap29_dup_answers.json'
d = json.load(open(p, encoding='utf-8'))
before = len(d['entries'])
d['entries'] = [e for e in d['entries'] if e['id'] == 'SuperTemporaryBoonRarityTrait']
print(f'{before} -> {len(d["entries"])} 条:', [e['id'] for e in d['entries']])
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
