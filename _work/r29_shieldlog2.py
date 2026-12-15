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

print('total', len(rows))
print('sample keys:', list(rows[0].keys()) if rows else None)
print('first time:', rows[0].get('time'), '| last time:', rows[-1].get('time'))

print()
print('=== 含「盾」的 send_message / recipe（最近 20 条）===')
hits = []
for d in rows:
    a = d.get('args') or ''
    if '盾' in a and ('send_message' in (d.get('tool') or '') or 'recipe' in (d.get('tool') or '')):
        hits.append(d)
for d in hits[-20:]:
    print('-' * 70)
    print(d.get('time'), '|', d.get('tool'))
    print((d.get('args') or '')[:1500])
print()
print('命中总数', len(hits))
