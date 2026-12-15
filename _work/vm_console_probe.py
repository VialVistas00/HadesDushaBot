# -*- coding: utf-8 -*-
"""探 qq-bridge 本地控制台（3100），找能触发一次会话的接口。"""
import json, os, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

tok = open(r'C:\qq-bridge\state\console-token', encoding='utf-8').read().strip()
print('console-token len =', len(tok))

BASE = 'http://127.0.0.1:3100'


def get(path, auth='bearer'):
    url = BASE + path
    req = urllib.request.Request(url)
    if auth == 'bearer':
        req.add_header('Authorization', 'Bearer ' + tok)
    elif auth == 'query':
        url += ('&' if '?' in url else '?') + 'token=' + tok
        req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            body = r.read().decode('utf-8', 'replace')
            return r.status, body[:600]
    except Exception as e:
        return None, f'{type(e).__name__}: {e}'


for path in ('/', '/api', '/api/state', '/api/status', '/state', '/health'):
    for auth in ('bearer', 'query'):
        code, body = get(path, auth)
        if code:
            print(f'[{code}] {path} ({auth}) -> {body[:300]}')
            break
