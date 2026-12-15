# -*- coding: utf-8 -*-
"""验证 MCP 侧的 hades_mine 能调通。"""
import json, os, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

PY = r'C:\Users\HPCT\tools\python\python.exe'
MCP = r'D:\hades-kb\tools\hades_kb_mcp.py'

env = dict(os.environ)
env['HADES_KB_TOKEN'] = 'vmdev'
env['HADES_KB_API'] = 'http://127.0.0.1:8137'

p = subprocess.Popen([PY, MCP], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=subprocess.PIPE, text=True, encoding='gbk', errors='replace',
                     bufsize=1, env=env)


def rpc(m):
    p.stdin.write(json.dumps(m) + '\n')
    p.stdin.flush()
    return json.loads(p.stdout.readline())


rpc({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {}})
tl = rpc({'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list', 'params': {}})
names = [t['name'] for t in tl['result']['tools']]
print('工具清单:', names)
print('含 hades_mine:', 'hades_mine' in names)

q = '\u963f\u91cc\u963f\u5fb7\u6d85\u7684\u7eb1\u7ebf\u63d0\u5347\u591a\u5c11\u7a00\u6709\u5ea6'
r = rpc({'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call',
         'params': {'name': 'hades_mine', 'arguments': {'query': q, 'game': 'hades1', 'save': False}}})
res = r['result']
print('\nisError:', res.get('isError'))
print(res['content'][0]['text'][:1400])

p.stdin.close()
p.terminate()
