# -*- coding: utf-8 -*-
"""用 DSH launch token 探测 3080 API，确认 intern provider 的模型目录。"""
import io, sys, os, re, json, urllib.request, urllib.error
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

LOG = r'C:\qq-bridge\logs\dshweb.out'
t = open(LOG, encoding='utf-8', errors='ignore').read()
m = re.findall(r'token=([\w\-]+)', t)
tok = m[-1] if m else ''
print('launch token:', (tok[:8] + '…') if tok else '<未找到>', len(tok))

BASE = 'http://127.0.0.1:3080'


def req(path, method='GET', payload=None, auth=True):
    url = BASE + path
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {'Content-Type': 'application/json'}
    if auth and tok:
        headers['Authorization'] = 'Bearer ' + tok
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=12) as resp:
            return resp.status, resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')[:250]
    except Exception as e:
        return None, f'{type(e).__name__}: {e}'


for p in ('/api/models', '/api/status', '/api/version', '/api/presets'):
    st, body = req(p)
    print(f'\n--- GET {p} -> {st}')
    print('   ', (body or '')[:400].replace('\n', ' '))

# 尝试 RPC 风格
for p, payload in (('/api/call', {'method': 'session.models', 'params': {}}),):
    st, body = req(p, 'POST', payload)
    print(f'\n--- POST {p} session.models -> {st}')
    print('   ', (body or '')[:800].replace('\n', ' '))
