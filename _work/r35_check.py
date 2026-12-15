# -*- coding: utf-8 -*-
"""看用户刚试的那一轮：唤醒时间、用了哪些工具、命中什么、多久出声、发了什么。"""
import io, sys, os, json, time, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def local(ts):
    try:
        dt = datetime.datetime.fromisoformat(str(ts).replace('Z', '+00:00'))
        return (dt + datetime.timedelta(hours=8)).strftime('%H:%M:%S')
    except Exception:
        return str(ts)

print('现在:', time.strftime('%H:%M:%S'))
print()
print('=== bridge.log 尾部 14 行 ===')
lines = [l for l in open(r'C:\qq-bridge\state\bridge.log', encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
for l in lines[-14:]:
    print('  ', l[:190])

print()
print('=== qq-activity 尾部 6 行 ===')
lines = [l for l in open(r'C:\qq-bridge\state\qq-activity.log', encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
for l in lines[-6:]:
    print('  ', l[:170])

print()
print('=== tool-calls 最近 20 条（本地时间）===')
rows = []
with open(r'C:\qq-bridge\state\tool-calls.jsonl', encoding='utf-8', errors='ignore') as f:
    for line in f:
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
print('  总', len(rows))
for d in rows[-20:]:
    t = local(d.get('time'))
    tool = (d.get('tool') or '').replace('mcp__', '')
    args = str(d.get('args') or '')
    print(f'  {t} {tool:38s} {args[:110]}')

print()
print('=== 最后一条 send 的正文 ===')
sends = [d for d in rows if 'send_message' in (d.get('tool') or '')]
if sends:
    d = sends[-1]
    print(' ', local(d.get('time')), (d.get('tool') or ''))
    try:
        a = json.loads(d.get('args') or '{}')
        print('  key:', a.get('key'))
        print(' ' + str(a.get('message') or a.get('messages'))[:900])
    except Exception:
        print(' ', (d.get('args') or '')[:700])
