# -*- coding: utf-8 -*-
"""查当前唤醒条件（含 keywords）到底存在哪，为什么会被闲聊触发。"""
import io, sys, os, json, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print('=== config.json: socialV2.wake / send ===')
cfg = json.load(open(r'C:\qq-bridge\config.json', encoding='utf-8'))
print(json.dumps(cfg.get('socialV2', {}), ensure_ascii=False, indent=2)[:1500])

print()
print('=== state/social-v2.json 顶层键 ===')
p = r'C:\qq-bridge\state\social-v2.json'
d = json.load(open(p, encoding='utf-8'))
print('  keys:', list(d.keys())[:20])

def find_wake(obj, path='$', out=None):
    if out is None:
        out = []
    if isinstance(obj, dict):
        if 'triggers' in obj or 'wake' in str(path).lower() or 'keywords' in obj:
            out.append((path, {k: obj[k] for k in ('mode', 'infinite', 'triggers', 'noActionLimit') if k in obj}))
        for k, v in obj.items():
            find_wake(v, path + '.' + k, out)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            find_wake(v, f'{path}[{i}]', out)
    return out

hits = find_wake(d)
for path, v in hits[:12]:
    print('  ', path, '->', json.dumps(v, ensure_ascii=False)[:300])

print()
print('=== bridge 源码里 keywords 相关默认 ===')
src = open(r'C:\qq-bridge\src\bridge.js', encoding='utf-8', errors='replace').read()
lines = src.split('\n')
n = 0
for i, l in enumerate(lines, 1):
    if 'keywords' in l:
        print(f'  {i}: {l.strip()[:150]}')
        n += 1
        if n >= 20:
            break
