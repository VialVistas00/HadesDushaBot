# -*- coding: utf-8 -*-
"""Simulate DSH agent calling MCP: verify hades_search / hades_answer via new retrieval."""
import json, os, subprocess

PY = r'C:\Users\HPCT\tools\python\python.exe'
MCP = r'D:\hades-kb\tools\hades_kb_mcp.py'

env = dict(os.environ)
env['HADES_KB_TOKEN'] = 'vmdev'          # DSH 启动 MCP 时就是靠这个环境变量传 token
env['HADES_KB_API'] = 'http://127.0.0.1:8137'

p = subprocess.Popen([PY, MCP], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=subprocess.PIPE, text=True, encoding='gbk', errors='replace',
                     bufsize=1, env=env)


def rpc(msg):
    p.stdin.write(json.dumps(msg) + '\n')
    p.stdin.flush()
    line = p.stdout.readline()
    return json.loads(line)


init = rpc({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {}})
print('initialize:', init['result']['serverInfo'])

tools = rpc({'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list', 'params': {}})
print('tools:', [t['name'] for t in tools['result']['tools']])

cases = [
    ('hades_search', {'query': '\u0042oss\u623f\u95f4 \u4f34\u5076 \u4e0d\u80fd\u53ec\u5524 \u7981\u7528', 'limit': 3}),
    ('hades_search', {'query': '\u67561\u7279\u653b\u6253\u7279\u6548\u8fd8\u662f\u7269\u7406', 'limit': 3}),
    ('hades_answer', {'query': '\u94f6\u9885\u7279\u6b8a\u600e\u4e48\u7528', 'limit': 3}),
]
for i, (name, args) in enumerate(cases, 10):
    r = rpc({'jsonrpc': '2.0', 'id': i, 'method': 'tools/call',
             'params': {'name': name, 'arguments': args}})
    txt = r['result']['content'][0]['text']
    print('\n' + '=' * 60)
    print('[%s] query=%r isError=%s' % (name, args['query'], r['result'].get('isError')))
    print(txt[:600])

p.stdin.close()
p.terminate()
