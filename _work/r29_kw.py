# -*- coding: utf-8 -*-
import os, io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = r'C:\qq-bridge\state\tool-calls.jsonl'
rows = []
with open(P, encoding='utf-8', errors='ignore') as f:
    for line in f:
        try:
            rows.append(json.loads(line))
        except Exception:
            pass

KEYS = ['狗', '刻耳柏洛斯', '第四层', '纱线', '稀有度']
print('total', len(rows))
for k in KEYS:
    hit = [d for d in rows if k in (d.get('args') or '') and 'send_message' in (d.get('tool') or '')]
    print(f'\n=== 关键词「{k}」: {len(hit)} 条 ===')
    for d in hit[-6:]:
        print('-' * 60)
        print(d.get('time'), '|', d.get('key'))
        print((d.get('args') or '')[:900])
