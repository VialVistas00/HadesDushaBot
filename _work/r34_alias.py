# -*- coding: utf-8 -*-
"""给「蜜酒」补别名：查两条目来源，生成 data 覆盖条目（不 merge，不重启）。"""
import io, sys, os, json, glob, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

LIB = r'D:\hades-kb\index\recipe_lib.json'
DATA = r'D:\hades-kb\data'
lib = json.loads(open(LIB, encoding='utf-8').read())

targets = ['romance_gift_mechanic', 'GiftPoints']
found = {}
for rid in targets:
    for g in lib:
        if rid in lib[g]:
            r = lib[g][rid]
            found[rid] = (g, r)
            print(f'=== {g}/{rid} kind={r.get("kind")} aliases={len(r.get("aliases") or [])}')
            print('  title:', r.get('title'))
            print('  aliases:', (r.get('aliases') or [])[:12])
            break

print()
print('=== 这两条在哪些 data 文件里 ===')
for fn in sorted(glob.glob(os.path.join(DATA, '*.json'))):
    try:
        doc = json.loads(open(fn, encoding='utf-8').read())
    except Exception:
        continue
    for e in doc.get('entries', []):
        if isinstance(e, dict) and e.get('id') in targets:
            print(f'  {os.path.basename(fn)} -> {e["id"]} aliases={len(e.get("aliases") or [])}')

print()
print('=== turn 是否结束（bridge.log 尾部）===')
lines = [l for l in open(r'C:\qq-bridge\state\bridge.log', encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
for l in lines[-6:]:
    print('  ', l[:180])
print('  现在:', time.strftime('%H:%M:%S'))
