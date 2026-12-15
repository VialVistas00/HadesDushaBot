# -*- coding: utf-8 -*-
"""第 ⑥ 步人格信号 + 8137 服务状态检查（只读，不改任何东西）。"""
import os, io, sys, json, re, subprocess, urllib.request
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BRIDGE = r'C:\qq-bridge'
STATE = os.path.join(BRIDGE, 'state')

# console-token
tok = None
for cand in ('console-token', 'console-token.txt', 'console.token'):
    p = os.path.join(STATE, cand)
    if os.path.isfile(p):
        tok = open(p, encoding='utf-8', errors='ignore').read().strip()
        print(f'[token] {p} -> {tok[:8]}…（{len(tok)} 字符）')
        break
if not tok:
    print('[token] 未找到 console-token')
    for f in sorted(os.listdir(STATE))[:40]:
        print('   state/:', f)

def http(url, timeout=6):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read().decode('utf-8', 'replace')
    except Exception as e:
        return None, f'{type(e).__name__}: {e}'

print()
print('=== /api/presets ===')
url = f'http://127.0.0.1:3100/api/presets?token={tok}' if tok else 'http://127.0.0.1:3100/api/presets'
st, body = http(url)
print('status:', st)
if body:
    print('body[:800]:', body[:800])
    print('含 hades-qa ?', 'hades-qa' in body)

print()
print('=== bridge.log 尾部 grep ===')
log = os.path.join(STATE, 'bridge.log')
if os.path.isfile(log):
    txt = open(log, encoding='utf-8', errors='ignore').read()
    lines = txt.split('\n')
    print('总行数', len(lines), '| 大小', os.path.getsize(log))
    hits = [l for l in lines if 'hades-qa' in l or '已挂载' in l]
    print('hades-qa/已挂载 命中', len(hits))
    for l in hits[-8:]:
        print('  ', l[:200])
    print('--- 最后 8 行 ---')
    for l in lines[-8:]:
        print('  ', l[:200])
else:
    print('未找到', log)

print()
print('=== 8137 health ===')
st, body = http('http://127.0.0.1:8137/health')
print('status:', st, '| body:', (body or '')[:300])
