# -*- coding: utf-8 -*-
"""探测 bridge 控制台可用端点（区分 404/401/200）。"""
import io, sys, os, json, urllib.request, urllib.error
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

tok = open(r'C:\qq-bridge\state\console-token', encoding='utf-8').read().strip()
BASE = 'http://127.0.0.1:3100'

CAND = ['/api/status', '/api/presets', '/api/sessions', '/api/activity', '/api/events',
        '/api/send', '/api/say', '/api/wake', '/api/ask', '/api/inject', '/api/test',
        '/api/config', '/api/settings', '/api/models', '/api/logs']


def get(path):
    url = f'{BASE}{path}?token={tok}'
    try:
        with urllib.request.urlopen(url, timeout=8) as r:
            return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')[:120]
    except Exception as e:
        return None, str(e)[:80]


for p in CAND:
    st, body = get(p)
    tag = 'OK ' if st == 200 else ('404' if st == 404 else str(st))
    print(f'  {tag:>4} {p:22s} {(body or "")[:80].replace(chr(10), " ")}')
