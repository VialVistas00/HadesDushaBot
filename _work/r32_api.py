# -*- coding: utf-8 -*-
"""读 bridge 控制台 token，探测可用 API，并查当前模型。"""
import io, sys, os, json, urllib.request, urllib.error
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

TOK = os.path.join(r'C:\qq-bridge', 'state', 'console-token')
tok = open(TOK, encoding='utf-8').read().strip() if os.path.isfile(TOK) else ''
print('console-token:', (tok[:8] + '…') if tok else '<缺失>', len(tok))

BASE = 'http://127.0.0.1:3100'


def get(path):
    url = BASE + path + (('&' if '?' in path else '?') + 'token=' + tok if tok else '')
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')[:300]
    except Exception as e:
        return None, f'{type(e).__name__}: {e}'


for p in ('/api/presets', '/api/status', '/api/health', '/api/models', '/api/sessions'):
    st, body = get(p)
    print()
    print(f'--- GET {p} -> {st}')
    print('   ', (body or '')[:600].replace('\n', ' '))
