# -*- coding: utf-8 -*-
"""抓取「盾3盾2写反了」前后的实际问答，判断是我们答错还是用户记错。"""
import os, io, sys, json, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = r'C:\qq-bridge\state\tool-calls.jsonl'
print('exists:', os.path.isfile(P), os.path.getsize(P) if os.path.isfile(P) else 0)

rows = []
with open(P, encoding='utf-8', errors='ignore') as f:
    for line in f:
        try:
            d = json.loads(line)
        except Exception:
            continue
        rows.append(d)

print('total rows', len(rows))
# 时间窗：2026-11-27T00:30 ~ 01:20
import datetime
def ts(d):
    t = d.get('time') or ''
    try:
        return datetime.datetime.fromisoformat(t.replace('Z', '+00:00'))
    except Exception:
        return None

lo = datetime.datetime(2026, 11, 27, 0, 30, tzinfo=datetime.timezone.utc)
hi = datetime.datetime(2026, 11, 27, 1, 30, tzinfo=datetime.timezone.utc)

sel = [d for d in rows if ts(d) and lo <= ts(d) <= hi]
print('window rows', len(sel))
for d in sel:
    tool = d.get('tool') or ''
    if 'send_message' in tool or 'recipe' in tool or 'search' in tool:
        a = d.get('args') or ''
        print('-' * 70)
        print(d.get('time'), '|', tool)
        print(a[:1200])
