# -*- coding: utf-8 -*-
"""还原这一轮的完整时间线：用户问了什么、turn 跑多久、有没有发出来。"""
import io, sys, os, json, time, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print('现在:', time.strftime('%H:%M:%S'))
print()
print('=== qq-activity 10:03 之后全部 ===')
for l in open(r'C:\qq-bridge\state\qq-activity.log', encoding='utf-8', errors='ignore').read().split('\n'):
    if l.strip() and l.strip().startswith('[10:0'):
        print('  ', l.strip()[:200])

print()
print('=== bridge.log 10:03 之后全部 ===')
for l in open(r'C:\qq-bridge\state\bridge.log', encoding='utf-8', errors='ignore').read().split('\n'):
    if l.strip() and ('[10:0' in l):
        print('  ', l.strip()[:200])

print()
print('=== tool-calls 10:02 之后（本地时间），只列工具名 ===')
rows = []
with open(r'C:\qq-bridge\state\tool-calls.jsonl', encoding='utf-8', errors='ignore') as f:
    for line in f:
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
for d in rows:
    ts = str(d.get('time') or '')
    try:
        dt = datetime.datetime.fromisoformat(ts.replace('Z', '+00:00')) + datetime.timedelta(hours=8)
    except Exception:
        continue
    if dt.strftime('%H:%M') >= '10:02':
        tool = (d.get('tool') or '').replace('mcp__hades-kb__', '').replace('mcp__onebot__', '')
        a = str(d.get('args') or '')
        if a == 'None' or not a:
            continue
        print(f'  {dt.strftime("%H:%M:%S")} {tool:26s} {a[:100]}')
