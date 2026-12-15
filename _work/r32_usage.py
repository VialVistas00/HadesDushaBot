# -*- coding: utf-8 -*-
"""看 bridge 最新活动 + token-usage 里记录的模型名，确认是否已切到 intern。"""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print('=== token-usage.jsonl 最后 5 条 ===')
p = r'C:\qq-bridge\state\token-usage.jsonl'
rows = []
with open(p, encoding='utf-8', errors='ignore') as f:
    for line in f:
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
print('总记录', len(rows))
for d in rows[-5:]:
    keep = {k: d.get(k) for k in ('time', 'key', 'model', 'provider', 'inputTokens', 'outputTokens', 'reasoningTokens') if k in d}
    print('  ', json.dumps(keep, ensure_ascii=False)[:220])

print()
print('=== 最近 10 条里出现的 model 集合 ===')
from collections import Counter
c = Counter(d.get('model') for d in rows[-10:])
print('  ', dict(c))

print()
print('=== bridge.log 最后 10 行 ===')
lines = [l for l in open(r'C:\qq-bridge\state\bridge.log', encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
for l in lines[-10:]:
    print('  ', l[:180])

print()
print('=== qq-activity.log 最后 5 行 ===')
lines = [l for l in open(r'C:\qq-bridge\state\qq-activity.log', encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
for l in lines[-5:]:
    print('  ', l[:160])
