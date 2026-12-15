# -*- coding: utf-8 -*-
"""排查：@ 之后没有任何反应。看 bridge / qq-activity / token-usage / dsh 日志。"""
import io, sys, os, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def tail(path, n=30, label=''):
    print('=' * 70)
    print('###', label or path)
    if not os.path.isfile(path):
        print('  !! 缺失', path)
        return
    mt = time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(path)))
    lines = [l for l in open(path, encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
    print(f'  行数 {len(lines)} | mtime {mt} | size {os.path.getsize(path)}')
    for l in lines[-n:]:
        print('  ', l[:200])

tail(r'C:\qq-bridge\state\bridge.log', 40, 'bridge.log')
tail(r'C:\qq-bridge\state\qq-activity.log', 15, 'qq-activity.log')
tail(r'C:\qq-bridge\logs\dshweb.out', 20, 'dshweb.out')

print('=' * 70)
print('### token-usage.jsonl 最后 6 条')
p = r'C:\qq-bridge\state\token-usage.jsonl'
rows = []
with open(p, encoding='utf-8', errors='ignore') as f:
    for line in f:
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
print('  总记录', len(rows))
for d in rows[-6:]:
    print('  ', json.dumps({k: d.get(k) for k in ('time', 'key', 'model', 'provider') if k in d}, ensure_ascii=False)[:200])
