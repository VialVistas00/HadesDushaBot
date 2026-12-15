# -*- coding: utf-8 -*-
"""重启后验证：8137 /health + _work/kb.out 是否出现「混合检索已就绪」。"""
import os, io, sys, urllib.request
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def get(url):
    try:
        with urllib.request.urlopen(url, timeout=8) as r:
            return r.status, r.read().decode('utf-8', 'replace')
    except Exception as e:
        return None, f'{type(e).__name__}: {e}'

st, body = get('http://127.0.0.1:8137/health')
print('health status:', st)
print('health body  :', body[:300])

p = r'D:\hades-kb\_work\kb.out'
if os.path.isfile(p):
    t = open(p, encoding='utf-8', errors='ignore').read()
    print('\nkb.out 大小:', os.path.getsize(p))
    lines = [l for l in t.split('\n') if l.strip()]
    print('--- 最后 15 行 ---')
    for l in lines[-15:]:
        print('  ', l[:200])
    print('\n含「混合检索已就绪」:', '混合检索已就绪' in t)
    print('含 混合/vector/vec :', any(k in t for k in ('混合', 'vector', 'vec')))
else:
    print('!! 未找到', p)

p2 = r'D:\hades-kb\_work\kb.err'
if os.path.isfile(p2):
    t = open(p2, encoding='utf-8', errors='ignore').read()
    print('\nkb.err 大小:', os.path.getsize(p2))
    if t.strip():
        print('--- 最后 10 行 ---')
        for l in t.strip().split('\n')[-10:]:
            print('  ', l[:200])
