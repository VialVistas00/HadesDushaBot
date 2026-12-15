# -*- coding: utf-8 -*-
"""从 KB 里挖杜莎（Dusa）的真实台词，作为 persona 的语料锚点。"""
import json, re, sys

sys.path.insert(0, r'D:\数据文件\项目\Hades杜莎bot\hades-kb')
P = r'D:\数据文件\项目\Hades杜莎bot\hades-kb\index\entries.jsonl'

TAG = re.compile(r'\{[^}]*\}|\$[\w\.]+(?:\[\d+\])?')

rows = []
with open(P, encoding='utf-8') as f:
    for line in f:
        d = json.loads(line)
        if d.get('lang') and d['lang'] != 'zh-CN':
            continue
        if '/zh-CN/' not in (d.get('file') or ''):
            continue
        eid = d.get('id') or ''
        txt = (d.get('text') or '')
        if not txt.strip():
            continue
        # Dusa 相关：id 里带 Dusa，或正文提到杜莎
        if 'Dusa' in eid or '杜莎' in txt:
            clean = TAG.sub('', txt).replace('\\n', ' ').strip()
            clean = re.sub(r'\s{2,}', ' ', clean)
            if len(clean) > 6:
                rows.append((eid, d.get('file', ''), clean))

print(f'共 {len(rows)} 条 Dusa 相关文本\n')

# 按来源分组
by_file = {}
for eid, f, t in rows:
    key = f.split('/')[-1]
    by_file.setdefault(key, []).append((eid, t))

for k, v in sorted(by_file.items(), key=lambda x: -len(x[1])):
    print(f'=== {k} ({len(v)}) ===')
    for eid, t in v[:14]:
        print(f'  [{eid}] {t[:150]}')
    print()
