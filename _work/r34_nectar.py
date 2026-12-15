# -*- coding: utf-8 -*-
"""查「蜜酒 / 蜜露 / Nectar」在库里是否能命中，以及 @ 那一轮现在到哪了。"""
import io, sys, os, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import recipe_lookup as rl

for q in ('蜜酒', '蜜露', '蜜酒怎么获得', 'Nectar', '仙酒'):
    r = rl.lookup(q)
    if r:
        print(f'[{q}] -> {r.get("id")} | {r.get("title")}')
        d = (r.get('description') or '')[:150]
        print('     desc:', d)
        fl = r.get('flat')
        if isinstance(fl, list) and fl:
            print('     flat:', fl[:3])
    else:
        print(f'[{q}] -> 未命中')
    print()

print('=== 当前 turn 进度（session 文件 mtime / tool-calls 尾部）===')
p = r'C:\qq-bridge\state\tool-calls.jsonl'
print('  tool-calls mtime', time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(p))))
rows = []
with open(p, encoding='utf-8', errors='ignore') as f:
    for line in f:
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
for d in rows[-8:]:
    print('  ', d.get('time'), '|', (d.get('tool') or '')[:40], '|', str(d.get('args'))[:110])

print()
print('=== bridge.log 尾部 5 行 ===')
lines = [l for l in open(r'C:\qq-bridge\state\bridge.log', encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
for l in lines[-5:]:
    print('  ', l[:200])
